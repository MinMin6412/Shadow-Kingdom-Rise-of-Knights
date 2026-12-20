from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from core.save_manager import SaveManager, auto_save
from core.team_manager import TeamManager
with TemporaryDirectory() as directory:
    team=TeamManager()
    team.set_main_hero('Arthur','warrior')
    team.add_companion('Leon','tanker')
    team.add_companion('Luna','mage')
    game=SimpleNamespace(team_manager=team,game_data={'gold':100})
    with patch('core.save_manager.BASE_DIR',Path(directory)):
        assert auto_save(game)=='Manual save required'
        manager=SaveManager(slot=2)
        manager.save(game)
        game.game_data['gold']=200
        assert auto_save(game)=='Auto-saved: Slot 2'
        assert manager.read()['game_data']['gold']==200
        manager.path.write_text('{broken')
        assert manager.read_recoverable()[1]
        manager.load(game)
        assert game.game_data['gold']==100
        assert manager.read()['game_data']['gold']==100
        assert not SaveManager(slot=1).path.exists()
        game.active_save_slot=None
        assert auto_save(game)=='Manual save required'
        manager.path.write_text('{broken')
        manager.backup.write_text('{broken')
        try: manager.load(game)
        except ValueError: pass
        else: raise AssertionError('Invalid backup accepted')
        assert game.game_data['gold']==100
print('ALL AUTO SAVE AND RECOVERY TESTS PASSED!')