import os
import shutil
import time
from typing import Any

import pygame

import constantes as c


class MediaCapture:
    def __init__(self, base_dir: str | None = None) -> None:
        if base_dir is None:
            base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas")
        self.base_dir: str = base_dir
        self.screenshot_dir: str = os.path.join(base_dir, "screenshots")
        self.recording_dir: str = os.path.join(base_dir, "recordings")
        self._recording: bool = False
        self._video_writer: Any = None
        self._current_session: str | None = None
        self._frame_index: int = 0
        self._use_cv2: bool = False
        self._use_ffmpeg: bool = False
        self._ffmpeg_path: str | None = None

    def screenshot(self, surface: pygame.Surface) -> str | None:
        os.makedirs(self.screenshot_dir, exist_ok=True)
        ts = time.strftime("%Y%m%d_%H%M%S")
        nombre = os.path.join(self.screenshot_dir, f"captura_{ts}.png")
        try:
            pygame.image.save(surface, nombre)
            return nombre
        except Exception:
            return None

    def _detectar_ffmpeg(self) -> str | None:
        for nombre in ("ffmpeg", "ffmpeg.exe"):
            if shutil.which(nombre):
                return nombre
        return None

    def start_recording(self) -> bool:
        if self._recording:
            return False
        self._recording = True
        self._frame_index = 0
        ts = time.strftime("%Y%m%d_%H%M%S")
        self._current_session = os.path.join(self.recording_dir, f"grabacion_{ts}")
        os.makedirs(self._current_session, exist_ok=True)

        self._video_writer = None
        self._use_cv2 = False
        self._use_ffmpeg = False

        try:
            import cv2

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # type: ignore[attr-defined]
            writer = cv2.VideoWriter(
                os.path.join(self._current_session, "video.mp4"),
                fourcc,
                60.0,
                (c.ANCHO, c.ALTO),
            )
            if writer is not None and writer.isOpened():
                self._video_writer = writer
                self._use_cv2 = True
                return True
        except Exception:
            pass

        ffmpeg = self._detectar_ffmpeg()
        if ffmpeg:
            self._ffmpeg_path = ffmpeg
            self._use_ffmpeg = True
            return True

        return True

    def stop_recording(self) -> str | None:
        if not self._recording:
            return None
        self._recording = False
        session = self._current_session
        try:
            if self._video_writer is not None:
                self._video_writer.release()
        except Exception:
            pass
        finally:
            self._video_writer = None

        if self._use_ffmpeg and session:
            assert self._ffmpeg_path is not None
            assert session is not None
            try:
                entrada = os.path.join(session, "frame_%06d.png")
                salida = os.path.join(session, "video.mp4")
                cmd = [
                    self._ffmpeg_path,
                    "-y",
                    "-framerate",
                    "60",
                    "-i",
                    entrada,
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    salida,
                ]
                import subprocess

                subprocess.run(
                    cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False
                )
                if os.path.exists(salida):
                    for nombre in os.listdir(session):
                        if nombre.startswith("frame_") and nombre.endswith(".png"):
                            os.remove(os.path.join(session, nombre))
            except Exception:
                pass

        self._current_session = None
        self._use_ffmpeg = False
        self._ffmpeg_path = None
        return session

    def capture_frame(self, surface: pygame.Surface) -> bool:
        if not self._recording:
            return False
        if self._video_writer is not None:
            try:
                data = pygame.image.tostring(surface, "RGB")
                import numpy as np

                frame = np.frombuffer(data, dtype=np.uint8).reshape((c.ALTO, c.ANCHO, 3))
                frame_bgr = frame[:, :, ::-1]
                self._video_writer.write(frame_bgr)
                return True
            except Exception:
                self._video_writer = None
        assert self._current_session is not None
        frame_path = os.path.join(self._current_session, f"frame_{self._frame_index:06d}.png")
        try:
            pygame.image.save(surface, frame_path)
            self._frame_index += 1
            return True
        except Exception:
            return False

    def is_recording(self) -> bool:
        return self._recording

    def frame_count(self) -> int:
        return self._frame_index
