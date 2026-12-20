from dataclasses import dataclass

@dataclass(frozen=True)
class ChapterBalance:
    level: int
    gold: int
    xp: int
    difficulty: str
    sky: tuple
    ground: tuple
    horizon: tuple

CHAPTER_BALANCE = {
    1: ChapterBalance(1,250,120,'Easy',(8,15,30),(20,29,40),(65,80,100)),
    2: ChapterBalance(3,400,180,'Normal',(8,30,19),(19,38,27),(62,100,72)),
    3: ChapterBalance(5,600,260,'Hard',(25,43,65),(48,65,82),(125,160,190)),
    4: ChapterBalance(8,850,350,'Very Hard',(45,12,12),(47,24,23),(130,65,45)),
    5: ChapterBalance(15,1200,500,'Boss',(26,10,42),(30,20,46),(105,65,140)),
}

def chapter_balance(chapter):
    return CHAPTER_BALANCE[chapter]

def prepare_enemies(manager, chapter):
    config = chapter_balance(chapter)
    enemies = manager.generate_enemy_team()
    for enemy in enemies:
        enemy['level'] = config.level
    return enemies