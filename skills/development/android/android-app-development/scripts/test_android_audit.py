import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import android_audit as a  # noqa: E402

NS = '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'


def manifest(body, app=""):
    return [f["rule"] for f in a.audit_manifest(f"{NS}<application {app}>\n{body}\n</application></manifest>")]


def kotlin(text, test=False):
    return [(f["rule"], f["line"]) for f in a.audit_kotlin(text, test)]


class Manifest(unittest.TestCase):
    FILTER = '<intent-filter><action android:name="%s"/></intent-filter>'

    def test_exported_is_required_with_a_filter(self):
        f = self.FILTER % "android.intent.action.MAIN"
        self.assertEqual(manifest(f'<activity android:name=".A">{f}</activity>'), ["exported-missing"])
        self.assertEqual(manifest(f'<activity android:name=".A" android:exported="true">{f}</activity>'), [])
        self.assertEqual(manifest('<activity android:name=".A"/>'), [])

    def test_open_service(self):
        self.assertEqual(manifest('<service android:name=".S" android:exported="true"/>'), ["exported-unprotected"])
        self.assertEqual(manifest('<service android:name=".S" android:exported="true" android:permission="p"/>'), [])
        self.assertEqual(manifest('<service android:name=".S" android:exported="true">'
                                  + self.FILTER % "androidx.car.app.CarAppService" + "</service>"), [])

    def test_widget_receiver_must_be_exported(self):
        self.assertEqual(manifest('<receiver android:name=".W" android:exported="true">'
                                  + self.FILTER % "android.appwidget.action.APPWIDGET_UPDATE" + "</receiver>"), [])

    def test_app_flags_and_bad_xml(self):
        self.assertEqual(manifest("", 'android:debuggable="true" android:usesCleartextTraffic="true"'), ["debuggable", "cleartext"])
        self.assertEqual(a.audit_manifest("<manifest>")[0]["rule"], "bad-xml")


class Kotlin(unittest.TestCase):
    def test_coroutines_and_compose(self):
        self.assertEqual(kotlin("GlobalScope.launch { }\nrunBlocking { }\nval s by f.collectAsState()\n"),
                         [("global-scope", 1), ("run-blocking", 2), ("collect-not-lifecycle-aware", 3)])
        self.assertEqual(kotlin("val s by f.collectAsStateWithLifecycle()"), [])

    def test_comments_and_strings_do_not_count(self):
        self.assertEqual(kotlin('// GlobalScope.launch\n/* runBlocking { } */\nval a = "runBlocking { }"\nval b = """GlobalScope.launch"""'), [])

    def test_view_model(self):
        text = ("class M @Inject constructor(\n  private val c: Context,\n) : ViewModel() {\n"
                "  val open = MutableStateFlow(1)\n  private val _s = MutableStateFlow(1)\n  val s = _s.asStateFlow()\n}\n"
                "class Fake { val x = MutableStateFlow(1) }\n")
        self.assertEqual(kotlin(text), [("view-model-holds-ui", 2), ("mutable-state-exposed", 4)])

    def test_application_context_does_not_leak(self):
        self.assertEqual(kotlin("class M(@ApplicationContext private val c: Context) : ViewModel() { }"),
                         [("view-model-needs-context", 1)])

    def test_glance_widget(self):
        self.assertEqual(kotlin("import androidx.glance.text.Text\nval s by f.collectAsState()"), [])

    def test_secret_in_log(self):
        self.assertEqual(kotlin('Log.d(TAG, "got $authToken")'), [("secret-in-log", 1)])
        self.assertEqual(kotlin('Log.d(TAG, "token refreshed")'), [])

    def test_tests_are_judged_by_their_own_rules(self):
        self.assertEqual(kotlin("runBlocking { }\nThread.sleep(500)", True), [("sleep-in-test", 2)])
        self.assertTrue(a.is_test(Path("app/src/androidTest/kotlin/A.kt")))
        self.assertTrue(a.is_test(Path("app/src/testDemo/kotlin/A.kt")))
        self.assertFalse(a.is_test(Path("app/src/main/kotlin/A.kt")))


class Main(unittest.TestCase):
    def run_main(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()):
            return a.main(list(argv)), o.getvalue()

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.run_main(t)[0], 2)
            (Path(t) / "build").mkdir()
            (Path(t) / "build" / "G.kt").write_text("GlobalScope.launch { }", encoding="utf-8")
            (Path(t) / "A.kt").write_text("GlobalScope.launch { }", encoding="utf-8")
            code, text = self.run_main(t, "--fail-on", "warn")
            self.assertEqual(code, 1)
            self.assertIn("1 file(s), 1 finding(s)", text)
            self.assertEqual(self.run_main(t, "--fail-on", "error")[0], 0)


if __name__ == "__main__":
    unittest.main()
