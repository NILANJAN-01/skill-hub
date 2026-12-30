import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aaos_audit as a  # noqa: E402

FEATURES = "".join(f'<uses-feature android:name="{f}" android:required="false"/>\n' for f in a.OPTIONAL)
DESC = '<meta-data android:name="com.android.automotive" android:resource="@xml/automotive_app_desc"/>'
OPTIMISED = '<meta-data android:name="distractionOptimized" android:value="true"/>'
CAR_ACTIVITY = (f'<activity android:name="{a.CAR_ACTIVITY}" android:exported="true" android:launchMode="singleTask" '
                f'android:theme="@android:style/Theme.DeviceDefault.NoActionBar">{OPTIMISED}</activity>')
HOST = '<uses-feature android:name="android.software.car.templates_host" android:required="true"/>'


def manifest(body="", app="", extra="", required="true"):
    return ('<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
            f'<uses-feature android:name="{a.CAR}" android:required="{required}"/>\n{FEATURES}{extra}'
            f"<application {app}>\n{body}\n</application></manifest>")


def rules(text, category="", desc=""):
    return [f["rule"] for f in a.audit_manifest(text, category, desc)]


class Template(unittest.TestCase):
    def test_correct_app(self):
        self.assertEqual(rules(manifest(DESC + CAR_ACTIVITY, extra=HOST)), [])

    def test_missing_parts(self):
        self.assertEqual(rules(manifest(), "template"), ["automotive-desc-missing", "car-activity-missing", "templates-host-missing"])
        broken = CAR_ACTIVITY.replace(OPTIMISED, "").replace("singleTask", "standard")
        self.assertEqual(rules(manifest(DESC + broken, extra=HOST)), ["car-activity-setup", "car-activity-setup"])

    def test_merged_manifest_uses_numbers(self):
        self.assertEqual(rules(manifest(DESC + CAR_ACTIVITY.replace("singleTask", "2"), extra=HOST)), [])

    def test_optional_car_feature(self):
        self.assertEqual(rules(manifest(DESC + CAR_ACTIVITY, extra=HOST, required="false")), ["car-feature-optional"])


class Media(unittest.TestCase):
    MEDIA = '<automotiveApp><uses name="media"/></automotiveApp>'

    def test_launcher_and_distraction(self):
        launcher = ('<activity android:name=".Main"><intent-filter><category android:name="android.intent.category.LAUNCHER"/>'
                    f"</intent-filter>{OPTIMISED}</activity>")
        self.assertEqual(rules(manifest(DESC + launcher, 'android:appCategory="audio"'), "", self.MEDIA),
                         ["distraction-optimised", "media-launcher"])
        self.assertEqual(rules(manifest(DESC, 'android:appCategory="audio"'), "", self.MEDIA), [])
        self.assertEqual(rules(manifest(DESC), "", self.MEDIA), ["media-category"])


class Parked(unittest.TestCase):
    def test_video_app(self):
        body = f'<activity android:name=".Player">{OPTIMISED}</activity>'
        self.assertEqual(rules(manifest(body, 'android:appCategory="video"', required="false")), ["distraction-optimised"])
        self.assertEqual(rules(manifest("", 'android:appCategory="game"', required="false")), [])

    def test_unknown_category_asks(self):
        self.assertEqual(rules(manifest(f'<activity android:name=".A">{OPTIMISED}</activity>')), ["unknown-category", "distraction-optimised"])


class Shared(unittest.TestCase):
    def test_android_auto_leftovers(self):
        text = manifest('<meta-data android:name="com.google.android.gms.car.application"/>', 'android:appCategory="video"',
                        '<uses-permission android:name="com.google.android.gms.permission.CAR_SPEED"/>')
        self.assertEqual(rules(text), ["android-auto-metadata", "android-auto-permission"])

    def test_play_features(self):
        plain = manifest().replace(FEATURES, "")
        self.assertEqual(rules(plain, "parked"), [])              # nothing asks for the feature
        wifi = '<uses-feature android:name="android.hardware.wifi"/>'
        self.assertEqual(rules(plain.replace("<application", wifi + "<application"), "parked"), ["play-feature-required"])
        fixed = '<activity android:name=".A" android:screenOrientation="sensorLandscape"/>'
        self.assertEqual(rules(manifest(fixed).replace(FEATURES, ""), "parked"), ["play-feature-implied"])
        self.assertEqual(rules(manifest(fixed), "parked"), [])

    def test_code(self):
        text = "import x.ALLOW_ALL_HOSTS_VALIDATOR\n// ALLOW_ALL_HOSTS_VALIDATOR\nreturn HostValidator.ALLOW_ALL_HOSTS_VALIDATOR\n"
        self.assertEqual([(f["rule"], f["line"]) for f in a.audit_code(text)], [("any-host-allowed", 3)])
        guarded = "if ((flags & FLAG_DEBUGGABLE) != 0) {\n  return HostValidator.ALLOW_ALL_HOSTS_VALIDATOR;\n}"
        self.assertEqual(a.audit_code(guarded), [])

    def test_car_permission_marks_a_car_app(self):
        text = manifest(extra='<uses-permission android:name="android.car.permission.CAR_POWERTRAIN"/>')
        root = a.ET.fromstring(text.replace(a.CAR, "x"))
        self.assertTrue(a.is_car_manifest(root))

    def test_main(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()) as o, \
                contextlib.redirect_stderr(io.StringIO()):
            top = Path(t)
            (top / "AndroidManifest.xml").write_text("<manifest><application/></manifest>", encoding="utf-8")
            self.assertEqual(a.main([t]), 2)                      # a phone app
            (top / "car").mkdir()
            (top / "car" / "AndroidManifest.xml").write_text(manifest(DESC), encoding="utf-8")
            (top / "lib" / "res" / "xml").mkdir(parents=True)
            (top / "lib" / "res" / "xml" / "automotive_app_desc.xml").write_text(Media.MEDIA, encoding="utf-8")
            self.assertEqual(a.main([t, "--fail-on", "warn"]), 1)
            self.assertEqual(a.main([t, "--fail-on", "error"]), 0)
            self.assertIn("media-category", o.getvalue())
            (top / "video").mkdir()                               # another app: the media description is not its own
            (top / "video" / "AndroidManifest.xml").write_text(
                manifest("", 'android:appCategory="video"', required="false"), encoding="utf-8")
            self.assertEqual(a.main([t, "--fail-on", "error"]), 0)


if __name__ == "__main__":
    unittest.main()
