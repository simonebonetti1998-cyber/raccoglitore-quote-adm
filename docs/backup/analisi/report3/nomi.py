BASE = {'1x2':'Esito finale 1X2','bothteamsscore':'Gol/No gol','doublechance':'Doppia chance','drawnobet':'Draw no bet (pareggio rimborsato)',
 'spreads':'Handicap asiatico','spreads-european':'Handicap europeo','totals':'Under/Over gol','teamtotals-team1':'Under/Over gol squadra di casa',
 'teamtotals-team2':'Under/Over gol squadra ospite','firstgoal':'Primo gol','lastgoal':'Ultimo gol','oddeven':'Pari/dispari gol',
 'oddeven-team1':'Pari/dispari gol casa','oddeven-team2':'Pari/dispari gol ospite','toscore-team1':'Segna la squadra di casa','toscore-team2':'Segna la squadra ospite',
 'wintonil-team1':'Casa vince a zero','wintonil-team2':'Ospite vince a zero','cleansheet-team1':'Casa non subisce gol','cleansheet-team2':'Ospite non subisce gol',
 'nobet-team1':'Rimborso se vince la casa','nobet-team2':'Rimborso se vince l\'ospite','winbothh-team1':'Casa vince entrambi i tempi','winbothh-team2':'Ospite vince entrambi i tempi',
 'wineitherh-team1':'Casa vince almeno un tempo','wineitherh-team2':'Ospite vince almeno un tempo','toscoreinbh-team1':'Casa segna in entrambi i tempi','toscoreinbh-team2':'Ospite segna in entrambi i tempi',
 'highestscoringh':'Tempo con piu gol','highestscoringh-team1':'Tempo con piu gol (casa)','highestscoringh-team2':'Tempo con piu gol (ospite)','halftime-fulltime':'Parziale/finale',
 'totals-corners':'Under/Over angoli','spreads-corners':'Handicap angoli','teamtotals-corners-team1':'Under/Over angoli casa','teamtotals-corners-team2':'Under/Over angoli ospite',
 '1x2-corners':'1X2 angoli','oddeven-corners':'Pari/dispari angoli','lastcorner':'Ultimo angolo','highestscoringh-corners':'Tempo con piu angoli',
 'totals-bookings':'Under/Over cartellini (punti)','teamtotals-bookings-team1':'Under/Over cartellini casa','teamtotals-bookings-team2':'Under/Over cartellini ospite',
 '1x2-bookings':'1X2 cartellini','oddeven-bookings':'Pari/dispari cartellini','totals-red-cards':'Espulsioni si/no','teamtotals-red-cards-team1':'Espulsione casa',
 'teamtotals-red-cards-team2':'Espulsione ospite','penaltyawarded':'Rigore si/no','teamtotals-penalties-awarded-team1':'Rigore per la casa','teamtotals-penalties-awarded-team2':'Rigore per l\'ospite',
 'totals-own-goals':'Autogol si/no','totals-shots':'Under/Over tiri','teamtotals-shots-team1':'Under/Over tiri casa','teamtotals-shots-team2':'Under/Over tiri ospite',
 '1x2-shotsongoal':'1X2 tiri in porta','totals-substitutions':'Under/Over sostituzioni'}
PER = {'fulltime':'', 'p1':' - 1 tempo', 'p2':' - 2 tempo', 'result':' (incl. suppl.)', 'overtime':' - supplementari'}
def nome(t, p): return BASE.get(t, t) + PER.get(p, ' - ' + str(p))
