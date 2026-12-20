from combat.battle_result import BattleStats
s = BattleStats()
e = {'side':'enemy','hp':0,'alive':False}
p = {'side':'player','hp':30,'alive':True}
s.record([(e,50),(p,60)])
s.record([(p,10)]) # healing is not damage
r=s.finish('player',[e],4,102.8)
assert (r['dealt'],r['received'],r['gold'],r['xp'],r['seconds']) == (50,30,250,120,102)
assert s.finish('enemy',[e],4,102)['gold']==0
assert s.finish('draw',[e],4,102)['title']=='DRAW'
print('ALL BATTLE RESULT TESTS PASSED!')