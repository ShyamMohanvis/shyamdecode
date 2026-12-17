"""
__init__.py — browser_recorder package
"""
from .browser_recorder import BrowserRecorder, SceneConfig, SceneResult
from .camera_director import (
    CameraKeyframe,
    CameraTrack,
    DesktopClip,
    wipe_transition,
    make_editorial_plate,
    paste_immersive_viewport,
)

__all__ = [
    "BrowserRecorder",
    "SceneConfig",
    "SceneResult",
    "CameraKeyframe",
    "CameraTrack",
    "DesktopClip",
    "wipe_transition",
    "make_editorial_plate",
    "paste_immersive_viewport",
]
