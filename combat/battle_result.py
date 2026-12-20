from combat.chapter_balance import chapter_balance

class BattleStats:
    def __init__(self):
        self.dealt = 0
        self.received = 0

    def record(self, before):
        for fighter, hp in before:
            loss = max(0, hp - fighter['hp'])
            if fighter['side'] == 'enemy':
                self.dealt += loss
            else:
                self.received += loss

    def finish(self, winner, enemies, rounds, seconds, chapter=1):
        config = chapter_balance(chapter)
        defeated = sum(not f['alive'] for f in enemies)
        return dict(title={'player':'VICTORY','enemy':'DEFEAT'}.get(winner,'DRAW'),
                    gold=config.gold if winner == 'player' else 0,
                    xp=config.xp if winner == 'player' else 0,
                    dealt=self.dealt, received=self.received,
                    defeated=defeated, total=len(enemies), rounds=rounds,
                    seconds=max(0,int(seconds)))