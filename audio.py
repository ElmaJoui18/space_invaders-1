import os

import pygame

from utilidades import get_asset_path

# estado de la pista actualmente en reproducción (nombre sin extensión)
musica_actual: str | None = None


class Audio:
    def __init__(self) -> None:
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.musica_volumen: float = 0.3
        self.sfx_volumen: float = 0.7
        self.intensidad: float = 1.0
        self.sfx: dict[str, pygame.mixer.Sound] = {}
        self.cargar_sfx()
        self._pending_music: tuple[str, int] | None = None
        self._pending_play_tick: int | None = None

    def cargar_sfx(self) -> None:
        ruta = get_asset_path(os.path.join("assets", "sfx"))
        os.makedirs(ruta, exist_ok=True)
        archivos = {
            "shoot": "shoot.wav",
            "explosion": "explosion.wav",
            "hit": "hit.wav",
            "click": "click.wav",
            "levelup": "levelup.wav",
            "dash": "dash.wav",
            "boss": "boss_appear.wav",
            "coin": "coin.wav",
            "asteroide_explosion": "asteroide_explosion.wav",
            "asteroide_rozar": "asteroide_rozar.wav",
            "timer_beep": "timer_beep.wav",
        }
        for clave, archivo in archivos.items():
            ruta_completa = os.path.join(ruta, archivo)
            if os.path.exists(ruta_completa):
                self.sfx[clave] = pygame.mixer.Sound(ruta_completa)
                self.sfx[clave].set_volume(self.sfx_volumen)

    def play(self, nombre: str) -> None:
        if nombre in self.sfx:
            self.sfx[nombre].set_volume(self.sfx_volumen)
            self.sfx[nombre].play()

    def set_music_volume(self, vol: float) -> None:
        self.musica_volumen = max(0.0, min(1.0, float(vol)))
        try:
            pygame.mixer.music.set_volume(self.musica_volumen * self.intensidad)
        except Exception as e:
            print(f"Error al establecer volumen de música: {e}")

    def set_intensidad(self, factor: float) -> None:
        """Ajusta dinámicamente la presencia musical (p.ej. sube en jefes o vida baja)."""
        factor = max(0.5, min(1.6, float(factor)))
        if abs(factor - self.intensidad) < 0.03:
            return
        self.intensidad = factor
        try:
            pygame.mixer.music.set_volume(min(1.0, self.musica_volumen * self.intensidad))
        except Exception:
            pass

    def set_sfx_volume(self, vol: float) -> None:
        self.sfx_volumen = max(0.0, min(1.0, float(vol)))
        for s in self.sfx.values():
            try:
                s.set_volume(self.sfx_volumen)
            except Exception as e:
                print(f"Error al establecer volumen de SFX: {e}")

    def play_musica(self, archivo: str, loop: int = -1) -> None:
        # Try both local and parent assets/music folders
        candidatos = []
        candidatos.append(get_asset_path(os.path.join("assets", "music", archivo)))
        for ruta in candidatos:
            ruta = os.path.normpath(ruta)
            if os.path.exists(ruta):
                try:
                    pygame.mixer.music.load(ruta)
                    pygame.mixer.music.set_volume(self.musica_volumen)
                    pygame.mixer.music.play(loop)
                except Exception as e:
                    print(f"Error cargando música {ruta}: {e}")
                return

    def play_music(self, nombre: str, loop: int = -1) -> None:
        global musica_actual
        # Si ya suena esta pista, no recargar (evita cortes). Pero si el canal
        # está libre (p.ej. fadeout pendiente interrumpido), sí forzar la carga.
        if musica_actual == nombre and pygame.mixer.music.get_busy():
            return
        # Build candidate paths: try exact name, then name without underscores, in local and parent music folders
        base_dir = os.path.dirname(__file__)
        # Try several normalized name variants: exact, remove underscores, replace with spaces, remove spaces
        variants = [
            nombre,
            nombre.replace("_", ""),
            nombre.replace("_", " "),
            nombre.replace(" ", "_"),
            nombre.replace(" ", ""),
        ]
        # deduplicate while preserving order
        seen: set[str] = set()
        deduped: list[str] = []
        for x in variants:
            if x not in seen:
                seen.add(x)
                deduped.append(x)
        variants = deduped
        candidatos = []
        for v in variants:
            candidatos.append(get_asset_path(os.path.join("assets", "music", f"{v}.mp3")))
            candidatos.append(get_asset_path(os.path.join("assets", "music", f"{v}.wav")))
            candidatos.append(get_asset_path(os.path.join("assets", "music", f"{v}.mp3")))
            candidatos.append(get_asset_path(os.path.join("assets", "music", f"{v}.wav")))
        try:
            found = False
            for ruta in candidatos:
                ruta = os.path.normpath(ruta)
                if os.path.exists(ruta):
                    try:
                        pygame.mixer.music.stop()
                        pygame.mixer.music.load(ruta)
                        pygame.mixer.music.play(loop)
                        pygame.mixer.music.set_volume(
                            min(1.0, self.musica_volumen * self.intensidad)
                        )
                        musica_actual = nombre
                        found = True
                        break
                    except Exception as e:
                        print(f"Error cargando música {ruta}: {e}")
            if not found:
                print(
                    f"Warning: música no encontrada para '{nombre}'. Buscado en {len(candidatos)} rutas."
                )
        except Exception as e:
            print(f"Error general al procesar música: {e}")

    def stop_music(self) -> None:
        pygame.mixer.music.stop()
        global musica_actual
        musica_actual = None

    def fade_music(self, tiempo_ms: int = 1500) -> None:
        pygame.mixer.music.fadeout(tiempo_ms)

    def queue_music(self, nombre: str, loop: int = -1, fade_ms: int = 1500) -> None:
        """Fade current music out and schedule `nombre` to play after fade_ms (non-blocking).
        Call `update(ta)` regularly from the main loop to trigger the play when ready."""
        global musica_actual
        if musica_actual == nombre:
            return
        try:
            pygame.mixer.music.fadeout(fade_ms)
        except Exception as e:
            print(f"Error al hacer fadeout de música: {e}")
        self._pending_music = (nombre, loop)
        self._pending_play_tick = pygame.time.get_ticks() + int(fade_ms)

    def update(self, ta: int) -> None:
        """Call from main loop with pygame.time.get_ticks() to process pending music changes."""
        if self._pending_music is None:
            return
        assert self._pending_play_tick is not None
        if ta >= self._pending_play_tick:
            nombre, loop = self._pending_music
            # use play_music which handles path lookup
            self.play_music(nombre, loop)
            self._pending_music = None
            self._pending_play_tick = None


audio = Audio()
