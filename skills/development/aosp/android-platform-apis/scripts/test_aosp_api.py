import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aosp_api as a  # noqa: E402

PUBLIC = """// Signature format: 2.0
package android.os {

  public final class PowerManager {
    method public boolean isInteractive();
    method @RequiresPermission(android.Manifest.permission.REBOOT) public void reboot(@Nullable String);
    field public static final int PARTIAL_WAKE_LOCK = 1; // 0x1
  }

  @Deprecated public final class PowerManager.WakeLock {
    method public void acquire(long);
  }

}
"""
SYSTEM = """package android.os {

  public final class PowerManager {
    method @RequiresPermission(anyOf={android.Manifest.permission.REBOOT, android.Manifest.permission.LOW}) public void nap();
    method @FlaggedApi("android.os.doze") public java.util.Map<java.lang.String,java.lang.Integer> stats(@NonNull java.util.List<java.lang.String>);
  }

}
package android {
  public static final class Manifest.permission {
    field public static final String REBOOT = "android.permission.REBOOT";
    field public static final String LOW = "android.permission.LOW";
  }
}
"""
CAR = """package android.car {
  public final class CarThingManager {
    method public int getThing();
  }
}
"""
MANIFEST = """<manifest>
<!-- <permission android:name="android.permission.OLD" android:protectionLevel="normal"/> -->
<permission android:name="android.permission.REBOOT"
    android:protectionLevel="signature|privileged" />
<permission android:name="android.permission.LOW"/>
</manifest>"""


class Tree(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = Path(tmp.name)
        for path, text in {
            "frameworks/base/core/api/current.txt": PUBLIC, "frameworks/base/core/api/system-current.txt": SYSTEM,
            "frameworks/base/core/res/AndroidManifest.xml": MANIFEST,
            "frameworks/base/core/java/android/os/PowerManager.java": "class PowerManager {\n  /** @hide */\n  void secret() {}\n}\n",
            "packages/services/Car/car-lib/api/current.txt": CAR, "packages/services/Car/car-lib/api/system-current.txt": "",
        }.items():
            f = self.top / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")

    def run_main(self, *argv, tree=True):
        with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()) as e:
            code = a.main([*argv, *(["--tree", str(self.top)] if tree else [])])
        return code, o.getvalue() + e.getvalue()

    def test_public_method_with_a_system_permission(self):
        code, text = self.run_main("find", "PowerManager.reboot")
        self.assertEqual(code, 0)
        self.assertIn("needs android.permission.REBOOT [signature|privileged]", text)
        self.assertIn("normal apps cannot hold", text)

    def test_any_of_and_flag(self):
        self.assertIn("REBOOT or android.permission.LOW [signature|privileged] [normal]", self.run_main("find", "PowerManager#nap")[1])
        self.assertIn("behind flag android.os.doze", self.run_main("find", "stats")[1])

    def test_class_shows_both_levels(self):
        text = self.run_main("find", "PowerManager")[1]
        self.assertIn("android.os.PowerManager  [public: any app]", text)
        self.assertIn("  system void nap()", text)
        self.assertNotIn("WakeLock", text)
        self.assertIn("deprecated", self.run_main("find", "PowerManager.WakeLock")[1])

    def test_missing_name_says_maybe_hidden(self):
        code, text = self.run_main("find", "PowerManager.secret")
        self.assertEqual(code, 1)
        self.assertIn("@hide", text)

    def test_source_and_permission(self):
        code, text = self.run_main("source", "PowerManager", "--grep", "@hide")
        self.assertEqual(code, 0)
        self.assertIn("2: /** @hide */", text)
        self.assertIn("priv-app", self.run_main("permission", "reboot")[1])
        self.assertEqual(self.run_main("permission", "android.permission.OLD")[0], 1)

    def test_missing_list_is_an_error_not_an_answer(self):
        (self.top / "frameworks/base/core/api/system-current.txt").unlink()
        code, text = self.run_main("find", "PowerManager")
        self.assertEqual(code, 2)
        self.assertIn("no API list", text)


class Parts(unittest.TestCase):
    def test_member_names(self):
        names = [e["name"] for e in a.parse(PUBLIC + SYSTEM, "public", "android") if e["kind"] != "class"]
        self.assertEqual(names, ["isInteractive", "reboot", "PARTIAL_WAKE_LOCK", "acquire", "nap", "stats", "REBOOT", "LOW"])

    def test_branch(self):
        self.assertEqual(a.branch_of("14"), "android14-release")
        self.assertEqual(a.branch_of("12L"), "android12L-release")
        self.assertEqual(a.branch_of("android14-qpr3-release"), "android14-qpr3-release")
        for bad in ("../x", "a/b", ""):
            self.assertRaises(ValueError, a.branch_of, bad)

    def test_android_version_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertRaises(SystemExit, a.main, ["find", "X"])

    def test_who(self):
        self.assertIn("user agrees", a.who("dangerous"))
        self.assertIn("vendorPrivileged", a.who("signature|privileged|vendorPrivileged"))


if __name__ == "__main__":
    unittest.main()
