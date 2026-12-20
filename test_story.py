from data.story_data import Dialogue, STORIES
for chapter in range(1, 6):
    d = Dialogue(chapter)
    assert d.shown == '' and d.objective
    d.update(0.1)
    assert len(d.shown) == 4
    d.advance()
    assert d.shown == d.text and d.index == 0
    d.advance()
    assert d.index == 1 and d.shown == ''
    while not d.finished:
        d.advance()
    assert d.finished
    d = Dialogue(chapter)
    d.skip()
    assert d.finished
print('ALL STORY TESTS PASSED!')