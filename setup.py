from setuptools import setup


APP = ["main.py"]

OPTIONS = {
    "argv_emulation": False,
    "iconfile": "resource/dot.icns",
    "resources": ["resource/dot_master.png"],
    "packages": ["PySide6", "shiboken6", "pygments"],
    "excludes": ["tkinter", "_tkinter"],
    "plist": {
        "CFBundleName": "Dot",
        "CFBundleDisplayName": ".dot",
        "CFBundleIdentifier": "com.drdaher.dot",
        "CFBundleShortVersionString": "0.1.0",
        "CFBundleVersion": "0.1.0",
        "NSHighResolutionCapable": True,
        "CFBundleDocumentTypes": [
            {
                "CFBundleTypeName": "Text and Source Code",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Alternate",
                "LSItemContentTypes": [
                    "public.plain-text",
                    "public.source-code",
                    "public.script",
                    "public.json",
                    "public.xml",
                    "public.html",
                    "public.comma-separated-values-text"
                ],
                "CFBundleTypeIconFile": "dot.icns"
            },
            {
                "CFBundleTypeName": "Other Documents",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Alternate",
                "LSItemContentTypes": [
                    "public.data"
                ],
                "CFBundleTypeIconFile": "dot.icns"
            }
        ]
    }
}

setup(
    name="Dot",
    version="0.1.0",
    app=APP,
    options={"py2app": OPTIONS}
)