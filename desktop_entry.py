"""Entry point for packaged builds only."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

check = "--smoke-test" in sys.argv
if check:
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", SDL_RENDER_DRIVER="software")
    temp = TemporaryDirectory()
    profile = Path(temp.name)
else:
    profile = Path.home() / ".shadow-kingdom"

from core import config_manager, save_manager
config_manager.BASE_DIR = save_manager.BASE_DIR = profile
from main import Game, main

if check:
    import pygame
    from screens.battle_arena import BattleArena
    from screens.world_map import WorldMap
    from screens.character_selection import CharacterSelection
    game = Game()
    def draw(scene, name):
        scene.update(0.016)
        scene.draw(game.screen)
        if "--capture" in sys.argv:
            pygame.image.save(game.screen, "docs/images/" + name + ".png")
    for _ in range(65):
        game.current_screen.update(0.016)
    draw(game.current_screen, "menu")
    select = CharacterSelection(game)
    select.select_character("warrior")
    draw(select, "heroes")
    game.team_manager.set_main_hero("Rowan", "warrior")
    game.game_data.update(player_name="Rowan", selected_class="warrior", level=1, lives=3, active_chapter=1)
    draw(WorldMap(game), "map")
    game.team_manager.generate_enemy_team()
    draw(BattleArena(game), "battle")
    save_manager.SaveManager().save(game)
    save_manager.SaveManager().load(game)
    game.save_settings()
    assert (profile / "saves/settings.json").exists()
    pygame.quit()
    temp.cleanup()
    print("Desktop smoke test passed")
else:
    main()
