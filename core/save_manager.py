import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from datetime import datetime, timezone
from collections import Counter
from data.shop_data import ITEMS
from core.team_manager import TeamManager
from settings import BASE_DIR

class SaveManager:
    VERSION = 1

    def __init__(self, directory=None, slot=1):
        if type(slot) is not int or slot not in (1, 2, 3):
            raise ValueError("Invalid save slot.")
        self.slot = slot
        self.directory = Path(directory) if directory is not None else BASE_DIR / 'saves'
        self.path = self.directory / f'save_{slot:02d}.json'

    @classmethod
    def validate(cls, payload):
        def require(condition):
            if not condition:
                raise ValueError('Invalid or unsupported save data.')
        def nonnegative(n):
            return type(n) is int and n >= 0
        require(isinstance(payload, dict) and payload.get('version') == cls.VERSION)
        data, team = payload.get('game_data'), payload.get('player_team')
        require(isinstance(data, dict) and isinstance(team, list) and len(team) in (1, 3))
        require(nonnegative(data.get('gold', 0)))
        require(type(data.get('lives', 3)) is int and 0 <= data.get('lives', 3) <= 3)
        bag = data.get('equipment_inventory', {})
        require(isinstance(bag, dict) and all(k in ITEMS and nonnegative(v) for k,v in bag.items()))
        used = Counter()
        for member in team:
            require(isinstance(member, dict))
            require(isinstance(member.get('name'), str) and bool(member['name'].strip()))
            require(member.get('class_type') in TeamManager.AVAILABLE_CLASSES)
            require(nonnegative(member.get('level')) and member['level'] >= 1 and nonnegative(member.get('xp', 0)))
            gear = member.get('equipment', {})
            require(isinstance(gear, dict))
            for slot, key in gear.items():
                require(isinstance(key, str) and key in ITEMS and ITEMS[key][2] == slot)
                used[key] += 1
        require(all(n <= bag.get(k, 0) for k,n in used.items()))
        chapters = data.get('completed_chapters', [])
        require(isinstance(chapters, list) and all(type(c) is int and 1 <= c <= 5 for c in chapters))
        require(sorted(set(chapters)) == list(range(1, len(chapters)+1)))
        history = data.get('battle_history', [])
        require(isinstance(history, list))
        for row in history:
            require(isinstance(row, dict) and type(row.get('chapter')) is int and 1 <= row['chapter'] <= 5 and row.get('title') in ('VICTORY','DEFEAT','DRAW') and nonnegative(row.get('rounds')) and nonnegative(row.get('seconds')))
        achievements = data.get('achievements', [])
        require(isinstance(achievements, list) and all(isinstance(a, str) for a in achievements))
        require(type(data.get('active_chapter', 1)) is int and 1 <= data.get('active_chapter', 1) <= 5)
        return data, team

    @property
    def backup(self):
        return self.path.with_suffix(".bak")

    def save(self, game):
        payload = dict(version=self.VERSION, saved_at=datetime.now(timezone.utc).isoformat(), game_data=game.game_data, player_team=game.team_manager.player_team)
        self.validate(payload)
        self.directory.mkdir(parents=True, exist_ok=True)
        try:
            previous = self.read()
        except (OSError, ValueError, TypeError):
            previous = None
        if previous is not None:
            self._write(previous, self.backup)
        elif not self.backup.exists():
            self._write(payload, self.backup)
        self._write(payload, self.path)
        game.active_save_slot = self.slot
        return self.path

    def _write(self, payload, destination):
        temp = None
        try:
            with NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.directory, delete=False) as f:
                temp = Path(f.name)
                json.dump(payload, f, ensure_ascii=False, indent=2, allow_nan=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, destination)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)

    def read(self):
        with self.path.open(encoding='utf-8') as f:
            payload = json.load(f)
        self.validate(payload)
        return payload

    def read_recoverable(self):
        try:
            return self.read(), False
        except (OSError, ValueError, TypeError):
            with self.backup.open(encoding="utf-8") as f:
                payload = json.load(f)
            self.validate(payload)
            return payload, True

    def load(self, game):
        payload, recovered = self.read_recoverable()
        if recovered:
            self._write(payload, self.path)
        data, team = self.validate(payload)
        data.setdefault("lives", 3)
        game.game_data = data
        game.team_manager.player_team = team[:1]
        game.team_manager.enemy_team = []
        game.active_save_slot = self.slot
        return payload


def auto_save(game):
    slot = getattr(game, "active_save_slot", None)
    if slot is None:
        return "Manual save required"
    try:
        SaveManager(slot=slot).save(game)
        return f"Auto-saved: Slot {slot}"
    except (OSError, ValueError, TypeError):
        return "Auto-save failed; save manually"