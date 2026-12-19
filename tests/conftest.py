import os
from pathlib import Path
import shutil
import subprocess

# Set headless Qt platform by default if not already configured
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def get_mads_executable() -> str:
    """Find MADS assembler executable across Windows and Linux environments."""
    if os.environ.get("MADS"):
        return os.environ["MADS"]
    which_mads = shutil.which("mads")
    if which_mads:
        return which_mads
    if os.path.isfile("/usr/local/bin/mads"):
        return "/usr/local/bin/mads"
    return "c:/Apps/Mad-Assembler-2.1.6/bin/windows_x86_64/mads.exe"


_MADS_EXECUTABLE = get_mads_executable()

# Hook subprocess.run so tests hardcoding Windows MADS path run transparently on Linux
_orig_subprocess_run = subprocess.run


def _patched_subprocess_run(cmd, *args, **kwargs):
    if isinstance(cmd, (list, tuple)) and len(cmd) > 0:
        cmd_str = str(cmd[0]).lower()
        if "mads" in cmd_str:
            cmd = list(cmd)
            cmd[0] = _MADS_EXECUTABLE
    return _orig_subprocess_run(cmd, *args, **kwargs)


subprocess.run = _patched_subprocess_run


_QT_ERROR: str | None = None
_QT_CHECKED = False
_IGNORED_GUI_TESTS: set[str] = set()


def _qt_available() -> bool:
    global _QT_ERROR, _QT_CHECKED
    if not _QT_CHECKED:
        _QT_CHECKED = True
        try:
            import PySide6.QtWidgets  # noqa: F401
            app = PySide6.QtWidgets.QApplication.instance()
            if app is None:
                app = PySide6.QtWidgets.QApplication(["test", "-platform", "offscreen"])
        except Exception as exc:  # missing native Qt libraries (e.g. libEGL)
            _QT_ERROR = f"{type(exc).__name__}: {exc}"
    return _QT_ERROR is None


def pytest_ignore_collect(collection_path, config):
    """Ignore PySide6 GUI tests if Qt native system libraries are missing.

    Ignored files are reported in the terminal summary so the drop in the
    test count is visible instead of silent.
    """
    path_str = str(collection_path)
    if ("studio" in path_str or "live_region_view" in path_str) and collection_path.suffix == ".py":
        if not _qt_available():
            _IGNORED_GUI_TESTS.add(collection_path.name)
            return True
    return False


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if _IGNORED_GUI_TESTS:
        terminalreporter.write_sep(
            "-", f"POMINIETO {len(_IGNORED_GUI_TESTS)} plikow testow GUI (Qt niedostepne)", yellow=True
        )
        terminalreporter.write_line(f"Powod: {_QT_ERROR}")
        for name in sorted(_IGNORED_GUI_TESTS):
            terminalreporter.write_line(f"  - {name}")
