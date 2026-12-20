from tempfile import TemporaryDirectory
from pathlib import Path
from core.config_manager import ConfigManager, DEFAULTS

with TemporaryDirectory() as directory:
    path = Path(directory) / 'settings.json'
    manager = ConfigManager(path)
    assert manager.load() == DEFAULTS
    data = dict(DEFAULTS, music_volume=.2, sfx_volume=.8, fullscreen=True, fps_limit=30, particles_enabled=False, show_fps=True)
    manager.save(data)
    assert manager.load() == data
    path.write_text('{broken')
    assert manager.load() == DEFAULTS
    path.write_text('{"fps_limit": 99, "music_volume": -1, "fullscreen": 1, "show_fps": true}')
    assert manager.load() == dict(DEFAULTS, show_fps=True)
    manager.save(DEFAULTS)
    assert manager.load() == DEFAULTS
    assert list(Path(directory).iterdir()) == [path]
print('ALL CONFIGURATION TESTS PASSED!')