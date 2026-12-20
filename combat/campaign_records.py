from combat.campaign import Campaign


class CampaignRecords:
    def __init__(self, data):
        self.data = data
        self.history = data.setdefault('battle_history', [])

    def record(self, chapter, result):
        if result.get('recorded'):
            return False
        if not 1 <= chapter <= len(Campaign.CHAPTERS):
            raise ValueError('Invalid chapter')
        if result['title'] not in ('VICTORY', 'DEFEAT', 'DRAW'):
            raise ValueError('Invalid result')
        self.history.append(dict(chapter=chapter, title=result['title'],
                                 rounds=result['rounds'], seconds=result['seconds']))
        result['recorded'] = True
        return True

    def summary(self):
        total = len(self.history)
        wins = sum(r['title'] == 'VICTORY' for r in self.history)
        defeats = sum(r['title'] == 'DEFEAT' for r in self.history)
        cleared = len(set(Campaign(self.data).completed) & set(range(1, len(Campaign.CHAPTERS)+1)))
        return dict(total=total, wins=wins, defeats=defeats, draws=total-wins-defeats,
                    rate=100*wins/total if total else 0, cleared=cleared,
                    percent=100*cleared/len(Campaign.CHAPTERS))

    def best(self, chapter):
        wins = [r for r in self.history if r['chapter'] == chapter and r['title'] == 'VICTORY']
        return min(wins, key=lambda r: (r['seconds'], r['rounds'])) if wins else None