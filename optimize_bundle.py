from pathlib import Path
import shutil
import subprocess

APP = Path("dist/Dot.app")
PYSIDE = APP / "Contents/Resources/lib/python3.14/PySide6"
QT = PYSIDE / "Qt"

KEEP_FRAMEWORKS = {
    "QtCore",
    "QtGui",
    "QtWidgets",
    "QtSvg",
    "QtDBus",
    "QtNetwork",
    "QtOpenGL",
    "QtPrintSupport",
    "QtConcurrent",
}

KEEP_BINDINGS = {
    "QtCore",
    "QtGui",
    "QtWidgets",
    "QtSvg",
}

KEEP_PLUGIN_GROUPS = {
    "platforms",
    "styles",
    "imageformats",
    "iconengines",
    "platforminputcontexts",
}


def remove(path):
    if not path.exists() and not path.is_symlink():
        return

    print(f"Removing: {path.name}")

    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def optimize_frameworks():
    for framework in sorted((QT / "lib").glob("Qt*.framework")):
        if framework.stem not in KEEP_FRAMEWORKS:
            remove(framework)


def optimize_bindings():
    for module in PYSIDE.glob("Qt*.abi3.so"):
        name = module.name.split(".")[0]

        if name not in KEEP_BINDINGS:
            remove(module)


def optimize_plugins():
    for name in (
        "libqpdf.dylib",
        "libqtvirtualkeyboardplugin.dylib",
    ):
        for plugin in (QT / "plugins").rglob(name):
            remove(plugin)

    for group in (QT / "plugins").iterdir():
        if group.is_dir() and group.name not in KEEP_PLUGIN_GROUPS:
            remove(group)

    for plugin in (QT / "plugins/platforms").glob("*.dylib"):
        if plugin.name != "libqcocoa.dylib":
            remove(plugin)


def optimize_resources():
    for name in ("qml", "metatypes", "libexec"):
        remove(QT / name)


def optimize_tools():
    for pattern in (
        "Assistant.app",
        "Designer.app",
        "Linguist.app",
        "balsam*",
        "lrelease",
        "lupdate",
        "qmlformat",
        "qmllint",
        "qmlls",
        "qsb",
        "svgtoqml",
        "libpyside6qml*.dylib",
    ):
        for path in PYSIDE.glob(pattern):
            remove(path)


def optimize_development_files():
    for name in (
        "glue",
        "include",
        "doc",
        "typesystems",
    ):
        remove(PYSIDE / name)

    for stub in PYSIDE.glob("Qt*.pyi"):
        remove(stub)


def validate_dependencies():
    missing = set()

    for binary in APP.rglob("*"):
        if not binary.is_file() or binary.is_symlink():
            continue

        with binary.open("rb") as file:
            magic = file.read(4)

        if magic not in (
            b"\xcf\xfa\xed\xfe",
            b"\xfe\xed\xfa\xcf",
            b"\xca\xfe\xba\xbe",
            b"\xca\xfe\xba\xbf",
        ):
            continue

        result = subprocess.run(
            ["otool", "-arch", "arm64", "-L", str(binary)],
            capture_output=True,
            text=True,
        )

        if result.returncode:
            raise RuntimeError(
                f"Unable to inspect {binary}: {result.stderr}"
            )

        for line in result.stdout.splitlines()[1:]:
            dependency = line.strip().split(" (")[0]

            if ".framework/" in dependency:
                for part in dependency.split("/"):
                    if part.startswith("Qt") and part.endswith(".framework"):
                        if not (QT / "lib" / part).exists():
                            missing.add(f"{binary.name}: {part}")

    if missing:
        raise RuntimeError("\n".join(sorted(missing)))

    print("SUCCESS: Qt framework dependency validation passed.")


if __name__ == "__main__":
    if not QT.is_dir():
        raise RuntimeError("Qt directory not found.")

    optimize_frameworks()
    optimize_bindings()
    optimize_plugins()
    optimize_resources()
    optimize_tools()
    optimize_development_files()
    validate_dependencies()

    print("SUCCESS: Bundle optimization completed.")
