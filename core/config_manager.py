import json
import os
import tempfile
from pathlib import Path
from settings import BASE_DIR, MUSIC_VOLUME, SFX_VOLUME, FPS

DEFAULTS = dict(music_volume=MUSIC_VOLUME, sfx_volume=SFX_VOLUME,
                fullscreen=False, fps_limit=FPS, particles_enabled=True, show_fps=False)

class ConfigManager:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else BASE_DIR / 'saves' / 'settings.json'

    @staticmethod
    def validate(data):
        result = DEFAULTS.copy()
        if not isinstance(data, dict):
            return result
        for key in ('music_volume', 'sfx_volume'):
            value = data.get(key)
            if type(value) in (int, float) and 0 <= value <= 1:
                result[key] = float(value)
        for key in ('fullscreen', 'particles_enabled', 'show_fps'):
            if type(data.get(key)) is bool:
                result[key] = data[key]
        if type(data.get('fps_limit')) is int and data['fps_limit'] in (30, 60, 120):
            result['fps_limit'] = data['fps_limit']
        return result

    def load(self):
        try:
            return self.validate(json.loads(self.path.read_text(encoding='utf-8')))
        except (OSError, ValueError):
            return DEFAULTS.copy()

    def save(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.path.parent, delete=False) as f:
                temp = Path(f.name)
                json.dump(self.validate(data), f, indent=2, allow_nan=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, self.path)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)