"""Grafici per il report 2 (stile presentazione: navy, blu acciaio, azzurro)."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm
for f in ['Inter-Regular', 'Inter-Medium', 'InterDisplay-Light']: fm.fontManager.addfont(f'assets/fonts/{f}.ttf')
plt.rcParams.update({'font.family': 'Inter', 'font.size': 8.5, 'axes.edgecolor': '#C9D0DB', 'axes.labelcolor': '#4A5868', 'xtick.color': '#4A5868', 'ytick.color': '#4A5868',
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#E6EAF1', 'grid.linewidth': 0.6, 'legend.frameon': False, 'figure.dpi': 200})
import matplotlib.dates as mdates
def fmt(ax, n=5):
    ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=n)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
NAVY, STEEL, SKY, GREY, GOLD = '#0F1B2A', '#3D6A8E', '#9FC6E6', '#9AA5B1', '#B08D57'
p = pd.read_csv('dati/portafoglio_iniziale.csv'); px = pd.read_csv('dati/prezzi_lug_ott.csv', index_col=0, parse_dates=True); r = px.pct_change().dropna()
w = (p.azioni*p.prezzo_acquisto); w = pd.Series((w/w.sum()).values, index=p.ticker); rp = r[p.ticker] @ w
def idx(s): return 100*(1+s).cumprod()
# 1. portafoglio vs SPX
fig, ax = plt.subplots(figsize=(6.6, 2.6)); ax.plot(idx(rp), color=NAVY, lw=1.6, label='Initial portfolio'); ax.plot(idx(r.SPX), color=SKY, lw=1.6, label='S&P 500')
ax.axhline(100, color=GREY, lw=0.6); ax.set_ylabel('Index, 30/06 = 100'); ax.legend(loc='upper left'); fmt(ax, 6); fig.tight_layout(); fig.savefig('assets/fig/f1_port_spx.png'); plt.close()
# 2. settori e stili
fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.0))
SH = {'Financial Services': 'Financials', 'Communication Services': 'Communication', 'Basic Materials': 'Materials'}
cols = [NAVY, STEEL, SKY, GOLD, '#7FA38C', '#C26B5B', GREY]
for k, (g, grp) in enumerate(p.groupby('settore')):
    ww = w[grp.ticker]/w[grp.ticker].sum(); axs[0].plot(idx(r[grp.ticker] @ ww), lw=1.2, color=cols[k % len(cols)], label=SH.get(g, g))
for k, s in enumerate(['Value', 'Growth', 'Momentum']):
    tk = p[p.stile == s].ticker; ww = w[tk]/w[tk].sum(); axs[1].plot(idx(r[tk] @ ww), lw=1.4, color=[NAVY, STEEL, SKY][k], label=s)
axs[1].plot(idx(r.SPX), lw=1, color=GREY, ls='--', label='S&P 500')
for a, t in zip(axs, ['By sector', 'By style']): a.set_title(t, fontsize=9, color=NAVY, loc='left'); a.axhline(100, color=GREY, lw=0.5); a.legend(fontsize=6.3, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.12)); fmt(a, 4)
fig.tight_layout(); fig.savefig('assets/fig/f2_settori_stili.png'); plt.close()
# 3. beta vs rendimento medio
beta = {t: r[t].cov(r.SPX)/r.SPX.var() for t in p.ticker}; mu = r[p.ticker].mean()*100
fig, ax = plt.subplots(figsize=(6.6, 2.8)); b = np.array([beta[t] for t in p.ticker]); m = mu.values
ax.scatter(b, m, s=22, color=STEEL, zorder=3)
for t, x, y in zip(p.ticker, b, m): ax.annotate(t, (x, y), xytext=(3, 2), textcoords='offset points', fontsize=6.5, color='#4A5868')
k_, q_ = np.polyfit(b, m, 1); xs = np.linspace(b.min(), b.max(), 10); ax.plot(xs, k_*xs+q_, color=NAVY, lw=0.9, ls='--')
ax.axvline(1, color=GREY, lw=0.6); ax.set_xlabel('Beta against the S&P 500 (Jul-Oct 2026)'); ax.set_ylabel('Average daily return (%)'); fig.tight_layout(); fig.savefig('assets/fig/f3_beta.png'); plt.close()
# 4. periodo di trading
tp = pd.read_csv('dati/prezzi_trading_close.csv', index_col=0, parse_dates=True); tp = tp[(tp.index >= '2026-11-23') & (tp.index <= '2026-12-18')]
reg = pd.concat([pd.read_csv('dati/ordini_24nov.csv').assign(data='2026-11-24', tipo='Buy'), pd.read_csv('dati/ordini_30nov.csv').assign(data='2026-11-30', tipo='Buy')])
reg = reg.rename(columns={'azioni_eseguite': 'q', 'prezzo_fill': 'px'})[['data', 'ticker', 'tipo', 'q', 'px']]
td = pd.read_csv('dati/trade_dicembre.csv').rename(columns={'azioni': 'q', 'prezzo': 'px'})[['data', 'ticker', 'tipo', 'q', 'px']]
reg = pd.concat([reg, td]); reg['data'] = pd.to_datetime(reg.data); reg['s'] = np.where(reg.tipo == 'Buy', 1, -1)
mov = pd.DataFrame({'data': pd.to_datetime(['2026-11-24', '2026-12-11', '2026-12-16']), 'a': [8.11, 181.95, 407.10]})
V = []
for d in tp.index:
    rr = reg[reg.data <= d]; q = (rr.q*rr.s).groupby(rr.ticker).sum(); cash = 1e6 - (rr.q*rr.px*rr.s).sum() + mov[mov.data <= d].a.sum()
    V.append((q*tp.loc[d, q.index]).sum() + cash)
V = pd.Series(V, index=tp.index); vb = 100*V/1e6; sb = 100*tp.SPX/tp.SPX.iloc[0]
fig, ax = plt.subplots(figsize=(6.6, 2.6)); ax.plot(vb, color=NAVY, lw=1.6, marker='o', ms=2.2, label='Actual portfolio (cash included)'); ax.plot(sb, color=SKY, lw=1.6, label='S&P 500')
for d, lab in [('2026-11-30', '2nd purchase'), ('2026-12-10', 'Fed hike'), ('2026-12-14', 'VLO to COP'), ('2026-12-17', 'MU to ANET, MA to CB')]:
    ax.axvline(pd.Timestamp(d), color=GOLD, lw=0.7, ls=':'); ax.text(pd.Timestamp(d), ax.get_ylim()[1] if False else vb.max()+0.6, lab, fontsize=6, color=GOLD, rotation=90, va='top', ha='right')
ax.axhline(100, color=GREY, lw=0.6); ax.set_ylabel('Index, 23/11 = 100'); ax.legend(loc='lower left'); fmt(ax, 6); fig.tight_layout(); fig.savefig('assets/fig/f4_trading.png'); plt.close()
print(V.round(2).to_string())
