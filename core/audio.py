
import pygame

from settings import (
    MUSIC_DIR,
    SFX_DIR,
    MUSIC_VOLUME,
    SFX_VOLUME
)


class AudioManager:

    def __init__(self):

        self.enabled = False

        self.music_volume = MUSIC_VOLUME
        self.sfx_volume = SFX_VOLUME

        self.sounds = {}
        self.current_music = None
        self.ambient_channel = None
        self.ambient_name = None

        # Initialize audio system
        try:

            if not pygame.mixer.get_init():
                pygame.mixer.init()

            self.enabled = True

        except pygame.error as error:

            print("Audio initialization failed:", error)
            return

        pygame.mixer.music.set_volume(
            self.music_volume
        )

        # Load sound effects
        self.load_sound("hover", "hover.wav")
        self.load_sound("click", "click.wav")
        for name in ("dark_knight_attack", "dark_knight_skill", "enemy_impact"):
            self.load_sound(name, name + ".wav")
        for name in ['warrior_attack', 'warrior_skill', 'tanker_attack', 'tanker_skill', 'assassin_attack', 'assassin_skill', 'mage_attack', 'mage_skill', 'boss_attack', 'boss_skill', 'guard', 'hit', 'critical', 'death', 'revival', 'potion']:
            self.load_sound(name, name + ".wav")

        for name in ["ambient_01", "ambient_02", "ambient_03", "ambient_04", "ambient_05", "victory", "game_over", "boss_rage"]:
            self.load_sound(name, name + ".wav")

    def load_sound(self, name, filename):

        if not self.enabled:
            return

        path = SFX_DIR / filename
        if not path.is_file():
            return

        try:

            sound = pygame.mixer.Sound(str(path))

            sound.set_volume(self.sfx_volume)

            self.sounds[name] = sound

        except (pygame.error, OSError) as error:

            print("Sound loading failed:", error)

    def play_sound(self, name):

        if not self.enabled:
            return

        sound = self.sounds.get(name)

        if sound is not None:
            sound.play()

    def play_music(self, filename, loops=-1):

        if not self.enabled:
            return

        if (
            self.current_music == filename
            and pygame.mixer.music.get_busy()
        ):
            return

        path = MUSIC_DIR / filename

        try:

            pygame.mixer.music.load(str(path))

            pygame.mixer.music.set_volume(
                self.music_volume
            )

            pygame.mixer.music.play(
                loops=loops,
                fade_ms=1500
            )

            self.current_music = filename

        except (pygame.error, OSError) as error:

            print("Music loading failed:", error)

    def stop_music(self, fade_ms=1000):

        if self.enabled:

            pygame.mixer.music.fadeout(fade_ms)

            self.current_music = None

    def set_music_volume(self, volume):

        self.music_volume = max(
            0.0, min(1.0, volume)
        )

        if self.enabled:

            pygame.mixer.music.set_volume(
                self.music_volume
            )

    def set_sfx_volume(self, volume):

        self.sfx_volume = max(
            0.0, min(1.0, volume)
        )

        for sound in self.sounds.values():

            sound.set_volume(self.sfx_volume)

    def stop_ambient(self):
        if self.ambient_channel is not None:
            self.ambient_channel.stop()
        self.ambient_channel = None
        self.ambient_name = None

    def start_ambient(self, chapter):
        name = f"ambient_{chapter:02d}"
        if self.ambient_name == name:
            return
        self.stop_ambient()
        sound = self.sounds.get(name)
        if self.enabled and sound is not None:
            self.ambient_channel = sound.play(loops=-1, fade_ms=600)
            if self.ambient_channel is not None:
                self.ambient_channel.set_volume(0.28)
                self.ambient_name = name

    def battle_outcome(self, winner):
        self.stop_ambient()
        self.stop_music(350)
        self.play_sound("victory" if winner == "player" else "game_over")

    def sync_screen(self, screen, game_data):
        name = type(screen).__name__
        chapter = game_data.get("active_chapter", 1)
        if name == "BattleArena":
            self.start_ambient(chapter if chapter in range(1, 6) else 1)
        else:
            self.stop_ambient()
        if name == "BattleArena":
            track = f"battle_{chapter:02d}.ogg" if chapter in range(1, 6) else "battle_01.ogg"
        elif name == "StoryDialogue":
            track = "story_theme.ogg"
        elif name in ("WorldMap", "CampaignProgress"):
            track = "world_theme.ogg"
        elif name in ("ShopScreen", "EquipmentScreen"):
            track = "merchant_theme.ogg"
        elif name == "FinalEnding":
            track = "ending_theme.ogg"
        elif name in ("MainMenu", "CharacterSelection", "CharacterCreation"):
            track = "menu_theme.mp3"
        else:
            return
        if not (MUSIC_DIR / track).is_file():
            track = "menu_theme.mp3"
        self.play_music(track)