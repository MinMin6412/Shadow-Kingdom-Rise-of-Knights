STORIES = {
    1: ('Defeat the invaders of the village.', [('Village Elder', 'Brave knights, darkness has consumed our village. The Shadow King has taken our people.'), ('Knight Captain', 'We will drive his servants out and search for the missing villagers.'), ('Village Elder', 'Follow the old road into the forest. The invaders guard the way.')]),
    2: ('Break through the cursed forest guardians.', [('Forest Keeper', 'The trees whisper of a stolen relic. Its power feeds the curse.'), ('Knight Captain', 'We must find the source and break the curse.'), ('Forest Keeper', 'Defeat the guardians. The trail leads north into the frozen mountains.')]),
    3: ('Defeat the guardians of the mountain relic.', [('Mountain Sentinel', 'An ancient relic lies beneath the ice. The Shadow King seeks its power.'), ('Knight Captain', 'We cannot let him claim it.'), ('Mountain Sentinel', 'Recover the relic and march toward the Crimson Fortress.')]),
    4: ('Defeat the fortress defenders.', [('Rebel Scout', 'The fortress guards the only road to the royal castle.'), ('Knight Captain', 'Then we shall open that road.'), ('Rebel Scout', 'Break their defenses. The kingdom is counting on you.')]),
    5: ('Defeat the final castle defenders.', [('Shadow King', 'You have come far, knights. But this kingdom belongs to the darkness.'), ('Knight Captain', 'Your reign ends here. We fight for the people of this kingdom.'), ('Shadow King', 'Then face my final guardians.')]),
}

class Dialogue:
    def __init__(self, chapter):
        self.objective, self.lines = STORIES[chapter]
        self.index = 0
        self.visible = 0.0
        self.finished = False

    @property
    def speaker(self):
        return self.lines[self.index][0]

    @property
    def text(self):
        return self.lines[self.index][1]

    @property
    def shown(self):
        return self.text[:int(self.visible)]

    def update(self, dt):
        self.visible = min(len(self.text), self.visible + max(0, dt) * 45)

    def advance(self):
        if self.finished:
            return
        if self.visible < len(self.text):
            self.visible = len(self.text)
        elif self.index + 1 < len(self.lines):
            self.index += 1
            self.visible = 0.0
        else:
            self.finished = True

    def skip(self):
        self.finished = True