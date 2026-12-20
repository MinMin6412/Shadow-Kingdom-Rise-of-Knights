class Campaign:
    CHAPTERS = ('The Forgotten Village', 'The Cursed Forest',
                'The Frozen Mountains', 'The Crimson Fortress',
                "The Shadow King's Castle")

    def __init__(self, data):
        self.data = data
        self.completed = data.setdefault('completed_chapters', [])

    def unlocked(self, chapter):
        return 1 <= chapter <= len(self.CHAPTERS) and (
            chapter == 1 or chapter - 1 in self.completed)

    def complete(self, chapter, winner):
        if winner == 'player' and self.unlocked(chapter) and chapter not in self.completed:
            self.completed.append(chapter)
            return True
        return False