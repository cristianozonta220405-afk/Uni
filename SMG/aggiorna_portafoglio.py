"""Portafoglio iniziale = tranche 24/11 + tranche 30/11. Prezzo = costo medio (fill reale se disponibile, altrimenti anteprima)."""
import pandas as pd
p = pd.read_csv('dati/portafoglio_iniziale.csv')
t1 = pd.read_csv('dati/ordini_24nov.csv').set_index('ticker'); t2 = pd.read_csv('dati/ordini_30nov.csv').set_index('ticker')
def leg(t):
    q = t.azioni_eseguite.fillna(t.azioni); px = t.prezzo_fill.fillna(t.prezzo_anteprima); return q, px
q1, px1 = leg(t1); q2, px2 = leg(t2)
q = q1.add(q2, fill_value=0); cost = (q1*px1).add(q2*px2, fill_value=0)
p['azioni'] = p.ticker.map(q).astype(int); p['prezzo_acquisto'] = p.ticker.map(cost/q).round(4)
p.to_csv('dati/portafoglio_iniziale.csv', index=False)
cv = p.azioni*p.prezzo_acquisto; print(p.assign(w=(cv/cv.sum()).round(4))[['ticker','azioni','prezzo_acquisto','w']].to_string(index=False))
print('investito', round(cv.sum(), 2), 'cash', round(1e6-cv.sum(), 2), 'stato t2:', set(t2.stato))
print((cv.groupby(p.settore).sum()/cv.sum()).round(4).to_string())
