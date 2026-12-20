"""Build a fresh x64 desktop archive without including saves or local config."""
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
windows = sys.platform == "win32"
if platform.machine().lower() not in ("x86_64", "amd64") or sys.platform not in ("linux", "win32"):
    raise SystemExit("Use x64 Windows or Linux")
target = "Windows" if windows else "Linux"
out = root / "dist"
out.mkdir(exist_ok=True)
with TemporaryDirectory() as folder:
    work = Path(folder)
    subprocess.run([sys.executable, "-m", "PyInstaller", "--onedir", "--noupx",
                    "--name", "ShadowKingdom", "--paths", str(root),
                    "--add-data", str(root / "assets") + ":assets", "--specpath", folder,
                    "--workpath", str(work / "cache"), "--distpath", str(work / "out"),
                    *(["--windowed"] if windows else []), "desktop_entry.py"], cwd=root, check=True)
    bundle = work / "out" / "ShadowKingdom"
    exe = "ShadowKingdom.exe" if windows else "ShadowKingdom"
    subprocess.run([str(bundle / exe), "--smoke-test"], cwd=work, check=True, timeout=120)
    (bundle / "START-HERE.txt").write_text(
        "Shadow Kingdom | Rise of Knights\n\nExtract the entire folder. Keep _internal beside the game.\n"
        + ("Double-click ShadowKingdom.exe." if windows else "Open a terminal in this folder and run ./ShadowKingdom")
        + "\nChoose New Game and pick a hero. F11 toggles fullscreen.\n"
        "Desktop saves and settings are in .shadow-kingdom/saves in your home directory.\n", encoding="utf-8")
    archive = shutil.make_archive(str(out / f"ShadowKingdom-{target}-x64"),
                                  "zip" if windows else "gztar", bundle.parent, bundle.name)
    print(archive)
