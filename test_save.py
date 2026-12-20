from tempfile import TemporaryDirectory
from types import SimpleNamespace
from copy import deepcopy
from core.save_manager import SaveManager
from core.team_manager import TeamManager

with TemporaryDirectory() as directory:
    manager = SaveManager(directory)
    team = TeamManager()
    team.set_main_hero('Arthur', 'warrior')
    team.add_companion('Leon', 'tanker')
    team.add_companion('Luna', 'mage')
    team.player_team[0].update(level=5, xp=20, equipment={'weapon':'steel_sword'})
    game = SimpleNamespace(team_manager=team, game_data={'gold':3300,'completed_chapters':[1,2], 'equipment_inventory':{'steel_sword':1}, 'achievements':[], 'battle_history':[{'chapter':1,'title':'VICTORY','rounds':4,'seconds':60}]})
    original = deepcopy((game.game_data,team.player_team))
    manager.save(game)
    game.game_data['gold'] = 0
    team.player_team.clear()
    manager.load(game)
    assert (game.game_data,team.player_team) == original
    previous = manager.path.read_bytes()
    game.game_data['gold'] = -1
    try: manager.save(game)
    except ValueError: pass
    else: raise AssertionError('Invalid save accepted')
    assert manager.path.read_bytes() == previous
    manager.load(game)
    manager.path.write_text('{broken')
    try: manager.load(game)
    except ValueError: pass
    else: raise AssertionError('Corrupt save accepted')
    assert (game.game_data,team.player_team) == original
    manager.path.unlink()
    try: manager.load(game)
    except FileNotFoundError: pass
    else: raise AssertionError('Missing save accepted')
print('ALL SAVE AND LOAD TESTS PASSED!')