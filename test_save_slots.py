from tempfile import TemporaryDirectory
from types import SimpleNamespace
from core.save_manager import SaveManager
from core.team_manager import TeamManager
with TemporaryDirectory() as directory:
    team=TeamManager()
    team.set_main_hero('Arthur','warrior')
    team.add_companion('Leon','tanker')
    team.add_companion('Luna','mage')
    game=SimpleNamespace(team_manager=team,game_data={})
    for slot in (1,2,3):
        game.game_data['gold']=slot*100
        SaveManager(directory,slot).save(game)
    for slot in (3,1,2):
        SaveManager(directory,slot).load(game)
        assert game.game_data['gold']==slot*100
    SaveManager(directory,2).path.write_text('{broken')
    try: SaveManager(directory,2).load(game)
    except ValueError: pass
    else: raise AssertionError('Invalid save accepted')
    assert game.game_data['gold']==200
    assert SaveManager(directory).read()['game_data']['gold']==100
    try: SaveManager(directory,4)
    except ValueError: pass
    else: raise AssertionError('Invalid slot accepted')
print('ALL SAVE SLOT TESTS PASSED!')