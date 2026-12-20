
from pathlib import Path

# Game Information
GAME_TITLE = "Shadow Kingdom: Rise of Knights"
GAME_VERSION = "0.1.0"

# Display Settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (212, 175, 55)
DARK_BLUE = (12, 16, 25)

# Asset Paths
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

BACKGROUND_DIR = ASSETS_DIR / "backgrounds"
CHARACTER_DIR = ASSETS_DIR / "characters"
ENEMY_DIR = ASSETS_DIR / "enemies"
EFFECT_DIR = ASSETS_DIR / "effects"
SOUND_DIR = ASSETS_DIR / "sounds"
FONT_DIR = ASSETS_DIR / "fonts"

# Audio directories

AUDIO_DIR = ASSETS_DIR / "audio"
MUSIC_DIR = AUDIO_DIR / "music"
SFX_DIR = AUDIO_DIR / "sfx"

# Default audio volume

MUSIC_VOLUME = 0.35
SFX_VOLUME = 0.60
