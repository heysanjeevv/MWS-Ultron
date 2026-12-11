"""Builds ULTRON.app (alias mode: the app runs friday_app.py from this folder), with a real app binary so macOS
asks for Microphone, Screen Recording and Accessibility permission in ULTRON's name.

    .venv/bin/python setup.py py2app -A
"""
from setuptools import setup

setup(
    app=["friday_app.py"],
    name="ULTRON",
    options={
        "py2app": {
            "iconfile": "assets/FRIDAY.icns",
            "plist": {
                "CFBundleName": "ULTRON",
                "CFBundleDisplayName": "ULTRON",
                "CFBundleIdentifier": "local.friday.assistant",
                "CFBundleShortVersionString": "1.0",
                "LSUIElement": True,
                "LSArchitecturePriority": ["arm64"],
                "LSEnvironment": {"PYTHONIOENCODING": "utf-8", "LANG": "en_US.UTF-8",
                                  "HF_HUB_DISABLE_PROGRESS_BARS": "1", "TQDM_DISABLE": "1"},
                "NSMicrophoneUsageDescription": "ULTRON listens when you tap Option or tap the orb, to hear your market question. Audio is transcribed on this Mac.",
            },
        }
    },
)
