from combat.campaign import Campaign
state = {}
c = Campaign(state)
assert c.unlocked(1) and not c.unlocked(2)
assert not c.complete(2, 'player')
assert not c.complete(1, 'enemy')
assert c.complete(1, 'player') and c.unlocked(2)
assert not c.complete(1, 'player')
assert Campaign(state).unlocked(2)
for n in range(2, 6):
    assert c.complete(n, 'player')
assert not c.unlocked(6)
print('ALL CAMPAIGN TESTS PASSED!')