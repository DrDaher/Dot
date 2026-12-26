from setuptools import setup


APP = ["main.py"]

OPTIONS = {
    "argv_emulation": False,
    "iconfile": "resource/dot.icns",
    "resources": [
        "resource/dot_master.png",
        "resource/dot_document_v3.icns",
        "resource/icons/material"
    ],
    "packages": ["PySide6", "shiboken6", "pygments"],
    "excludes": ["tkinter", "_tkinter"],
    "plist": {
        "CFBundleName": "Dot",
        "CFBundleDisplayName": ".dot",
        "CFBundleIdentifier": "com.drdaher.dot",
        "CFBundleShortVersionString": "0.2.0",
        "CFBundleVersion": "0.2.0",
        "NSHighResolutionCapable": True,
        "CFBundleDocumentTypes": [
            {
                "CFBundleTypeName": "Configuration File",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Default",
                "CFBundleTypeExtensions": [
                    "ini",
                    "cfg",
                    "conf",
                    "config",
                    "editorconfig"
                ],
                "CFBundleTypeIconFile": "dot_document_v3.icns"
            },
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
                "CFBundleTypeIconFile": "dot_document_v3.icns"
            },
            {
                "CFBundleTypeName": "Other Documents",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Alternate",
                "LSItemContentTypes": [
                    "public.data"
                ],
                "CFBundleTypeIconFile": "dot_document_v3.icns"
            }
        ]
    }
}

setup(
    name="Dot",
    version="0.2.0",
    app=APP,
    options={"py2app": OPTIONS}
)