from combat.campaign_records import CampaignRecords
from combat.campaign import Campaign

data={}
r=CampaignRecords(data)
assert r.summary()['rate']==0
for chapter in range(1,6):
    result=dict(title='VICTORY', rounds=4, seconds=90)
    assert Campaign(data).complete(chapter,'player')
    assert r.record(chapter,result)
    assert not r.record(chapter,result)
assert r.summary()['percent']==100
r.record(1,dict(title='VICTORY',rounds=3,seconds=60))
r.record(1,dict(title='DEFEAT',rounds=2,seconds=20))
r.record(1,dict(title='DRAW',rounds=2,seconds=30))
assert r.best(1)['seconds']==60
assert r.summary()==dict(total=8,wins=6,defeats=1,draws=1,rate=75,cleared=5,percent=100)
assert CampaignRecords(data).summary()==r.summary()
print('ALL CAMPAIGN RECORD TESTS PASSED!')