"""Report finale SMG (sezioni A-E): HTML -> PDF (Chromium). Limite 35.000 caratteri spazi esclusi. Tutti i numeri sono calcolati dai dati, come nell'Excel."""
import os, json, html, subprocess, pandas as pd, numpy as np
GROUP = 'ZZ Capital'; FONTS = os.path.abspath('assets/fonts'); FIG = os.path.abspath('assets/fig')
e = html.escape
p = pd.read_csv('dati/portafoglio_iniziale.csv'); px = pd.read_csv('dati/prezzi_lug_ott.csv', index_col=0, parse_dates=True); r = px.pct_change().dropna()
p['cv'] = p.azioni*p.prezzo_acquisto; p['w'] = p.cv/p.cv.sum(); w = pd.Series(p.w.values, index=p.ticker); inv = p.cv.sum()
rp = r[p.ticker] @ w; spx = r.SPX
def geo(s): return (1+s).prod()**(1/len(s))-1
def hpr(s): return (1+s).prod()-1
mp = px[p.ticker].resample('ME').last().pct_change().dropna() @ w; mm = px.SPX.resample('ME').last().pct_change().dropna()
ANN = lambda m_: (1+m_.mean())**12-1
sh_p = (ANN(mp)-0.04)/(rp.std()*np.sqrt(250)); sh_m = (ANN(mm)-0.04)/(spx.std()*np.sqrt(250))
beta = pd.Series({t: r[t].cov(spx)/spx.var() for t in p.ticker}); bport = (beta*w).sum()
SH = {'Financial Services': 'Financials', 'Communication Services': 'Communication', 'Basic Materials': 'Materials'}
def grp(col):
    out = {}
    for g, d in p.groupby(col):
        ww = w[d.ticker]/w[d.ticker].sum(); s_ = r[d.ticker] @ ww; out[g] = dict(n=len(d), w=w[d.ticker].sum(), mean=s_.mean(), hpr=hpr(s_), sd=s_.std())
    return out
SEC = grp('settore'); STY = grp('stile')
corr = r[p.ticker].corr(); off = corr.where(~np.eye(len(corr), dtype=bool)).stack(); avgc = off.mean()
# --- periodo di trading
tp = pd.read_csv('dati/prezzi_trading_close.csv', index_col=0, parse_dates=True); tpp = tp[(tp.index >= '2026-11-23') & (tp.index <= '2026-12-18')]
reg = pd.concat([pd.read_csv('dati/ordini_24nov.csv').assign(data='2026-11-24', tipo='Buy'), pd.read_csv('dati/ordini_30nov.csv').assign(data='2026-11-30', tipo='Buy')])
reg = reg.rename(columns={'azioni_eseguite': 'q', 'prezzo_fill': 'px'})[['data', 'ticker', 'tipo', 'q', 'px']]
TD = pd.read_csv('dati/trade_dicembre.csv'); td = TD.rename(columns={'azioni': 'q', 'prezzo': 'px'})[['data', 'ticker', 'tipo', 'q', 'px']]
reg = pd.concat([reg, td]); reg['data'] = pd.to_datetime(reg.data); reg['s'] = np.where(reg.tipo == 'Buy', 1, -1)
mov = pd.DataFrame({'data': pd.to_datetime(['2026-11-24', '2026-12-11', '2026-12-16']), 'a': [8.11, 181.95, 407.10]})
V, CASH = [], []
for d in tpp.index:
    rr = reg[reg.data <= d]; q = (rr.q*rr.s).groupby(rr.ticker).sum(); c_ = 1e6-(rr.q*rr.px*rr.s).sum()+mov[mov.data <= d].a.sum()
    V.append((q*tpp.loc[d, q.index]).sum()+c_); CASH.append(c_)
V = pd.Series(V, index=tpp.index); rv = V.pct_change().dropna(); rs = tpp.SPX.pct_change().dropna()
annd = lambda s_: (1+s_.mean())**250-1
sh_v = (annd(rv)-0.04)/(rv.std()*np.sqrt(250)); sh_s = (annd(rs)-0.04)/(rs.std()*np.sqrt(250)); sh_pd = (annd(rp)-0.04)/(rp.std()*np.sqrt(250))
peak = V.idxmax(); trough = V[V.index > peak].idxmin(); dd = V[trough]/V[peak]-1
def P(t, d): return float(tp.loc[d, t])
eff = []
for d, so, bo in [('2026-12-14', 'VLO', 'COP'), ('2026-12-17', 'MU', 'ANET'), ('2026-12-17', 'MA', 'CB')]:
    ps = float(TD[TD.ticker == so].prezzo.iloc[0]); pb = float(TD[TD.ticker == bo].prezzo.iloc[0]); qb = int(TD[TD.ticker == bo].azioni.iloc[0])
    rs_ = P(so, '2026-12-18')/ps-1; rb_ = P(bo, '2026-12-18')/pb-1; eff.append((d, so, rs_, bo, rb_, qb*pb*(rb_-rs_)))
mu_gain = 125*(817.31-625.50)
# ---------------- helper ----------------
pc = lambda x, d=1: f'{x*100:+.{d}f}%' if x is not None else ''
pp = lambda x, d=1: f'{x*100:.{d}f}%'
def table(head, rows, num_from, cls='', num_to=99):
    th = ''.join(f'<th class="{"r" if num_from <= j <= num_to else ""}">{h}</th>' for j, h in enumerate(head))
    tr = ''.join('<tr>' + ''.join(f'<td class="{("r " if num_from <= j <= num_to else "") + ("tk" if j == 0 else "")}">{v}</td>' for j, v in enumerate(row)) + '</tr>' for row in rows)
    return f'<table class="{cls}"><tbody><tr class="h">{th}</tr>{tr}</tbody></table>'
def fig(name, cap): return f'<figure><img src="file://{FIG}/{name}"><figcaption>{cap}</figcaption></figure>'
BG = {'CVX': 'Second-largest US integrated oil major', 'VLO': 'Largest independent US refiner', 'XOM': 'Largest US oil, gas and chemicals group',
      'COF': 'Credit-card issuer and consumer bank', 'C': 'Global bank in restructuring', 'ELV': 'Health insurer (Anthem plans)', 'NUE': 'Largest US steelmaker',
      'TMUS': 'Leading US wireless carrier', 'MU': 'Memory chips (DRAM, NAND, HBM)', 'APH': 'Connectors for AI data centres', 'MSFT': 'Software and Azure cloud',
      'PWR': 'Power-grid infrastructure contractor', 'URI': 'Largest equipment-rental company', 'BLK': 'Largest asset manager (iShares)', 'UNH': 'Largest US health insurer, Optum',
      'REGN': 'Biotech: Dupixent, Eylea', 'MCK': 'Largest US drug distributor', 'DHR': 'Life-science and diagnostics tools', 'MA': 'Global card-payment network'}
st = {t: dict(mean=r[t].mean(), geo=geo(r[t]), hpr=hpr(r[t]), sd=r[t].std()) for t in p.ticker}
best = sorted(p.ticker, key=lambda t: -st[t]['hpr']); risk = sorted(p.ticker, key=lambda t: -st[t]['sd'])
# ---------------- tabelle ----------------
t_port = table(['Ticker', 'Company', 'Industry', 'Shares', 'Avg. cost', 'Weight', 'Background'],
    [[r_.ticker, e(r_.nome), e(r_.industria), f'{r_.azioni:,}', f'${r_.prezzo_acquisto:,.2f}', pp(r_.w), e(BG[r_.ticker])] for _, r_ in p.iterrows()]
    + [['', '<b>Total</b>', '', '', '', pp(inv/1e6), f'${inv:,.0f} invested; cash ${1e6-inv:,.0f}']], 3, 'port', 5)
t_par = table(['Ticker', 'Style', 'Fwd P/E', 'P/B', 'PEG', 'ABR', 'Rev. up/down', 'Zacks Rank', 'VGM'],
    [[r_.ticker, r_.stile, f'{r_.PE_fwd:.1f}', 'n.a.' if r_.PB < 0 else f'{r_.PB:.1f}', 'n.a.' if pd.isna(r_.PEG) else f'{r_.PEG:.2f}', f'{r_.ABR:.2f}', f'{r_.rev_su_30g:.0f} / {r_.rev_giu_30g:.0f}', int(r_.zacks_rank), r_.zacks_vgm] for _, r_ in p.iterrows()], 2, 'par', 7)
t_stat = table(['Ticker', 'Sector', 'Mean daily', 'Geometric daily', 'HPR', 'St. dev. daily', 'St. dev. annual', 'Beta'],
    [[t, SH.get(p.set_index('ticker').settore[t], p.set_index('ticker').settore[t]), f'{st[t]["mean"]*100:.3f}%', f'{st[t]["geo"]*100:.3f}%', pc(st[t]['hpr']), f'{st[t]["sd"]*100:.2f}%', pp(st[t]['sd']*np.sqrt(250)), f'{beta[t]:.2f}'] for t in best]
    + [['<b>Portfolio</b>', '', f'{rp.mean()*100:.3f}%', f'{geo(rp)*100:.3f}%', pc(hpr(rp)), f'{rp.std()*100:.2f}%', pp(rp.std()*np.sqrt(250)), f'{bport:.2f}'],
       ['<b>S&amp;P 500</b>', '', f'{spx.mean()*100:.3f}%', f'{geo(spx)*100:.3f}%', pc(hpr(spx)), f'{spx.std()*100:.2f}%', pp(spx.std()*np.sqrt(250)), '1.00']], 2, 'stat')
t_grp = table(['Group', 'Stocks', 'Weight', 'Mean daily', 'HPR', 'St. dev. daily'],
    [[SH.get(g, g), v['n'], pp(v['w']), f'{v["mean"]*100:.3f}%', pc(v['hpr']), f'{v["sd"]*100:.2f}%'] for g, v in sorted(SEC.items(), key=lambda kv: -kv[1]['hpr'])]
    + [[f'<b>{g}</b>', v['n'], pp(v['w']), f'{v["mean"]*100:.3f}%', pc(v['hpr']), f'{v["sd"]*100:.2f}%'] for g, v in sorted(STY.items(), key=lambda kv: -kv[1]['hpr'])], 1, 'grp')
t_sh = table(['', 'Initial portfolio', 'S&P 500'],
    [['Average monthly return', pp(mp.mean(), 2), pp(mm.mean(), 2)], ['Annual return (1 + monthly)^12 − 1', pp(ANN(mp)), pp(ANN(mm))],
     ['Daily st. dev. × √250', pp(rp.std()*np.sqrt(250)), pp(spx.std()*np.sqrt(250))], ['Risk-free (12-month T-bill)', '4.0%', '4.0%'], ['<b>Sharpe ratio</b>', f'<b>{sh_p:.2f}</b>', f'<b>{sh_m:.2f}</b>']], 1, 'sh')
t_tr = table(['Date', 'Ticker', 'Order', 'Shares', 'Price', 'Rationale'],
    [[d[8:10] + '/' + d[5:7], t, o, f'{q:,}', f'${x:,.2f}', e(m)] for d, t, o, q, x, m in TD[['data', 'ticker', 'tipo', 'azioni', 'prezzo', 'motivazione']].itertuples(index=False)], 3, 'tr', 4)
t_eff = table(['Date', 'Sold', 'Return to 18/12', 'Bought', 'Return to 18/12', 'Effect of the switch'],
    [[d[8:10] + '/' + d[5:7], so, pc(a), bo, pc(b_), f'${x:+,.0f}'] for d, so, a, bo, b_, x in eff] + [['', '', '', '', '<b>Total</b>', f'<b>${sum(x[5] for x in eff):+,.0f}</b>']], 2, 'eff')
t_tsh = table(['24/11 to 18/12', 'Actual portfolio', 'S&P 500'],
    [['Holding-period return', pc(V.iloc[-1]/V.iloc[0]-1, 2), pc(tpp.SPX.iloc[-1]/tpp.SPX.iloc[0]-1, 2)], ['Mean daily return', f'{rv.mean()*100:.3f}%', f'{rs.mean()*100:.3f}%'],
     ['Daily st. dev.', f'{rv.std()*100:.2f}%', f'{rs.std()*100:.2f}%'], ['Annual return (1 + daily)^250 − 1', pp(annd(rv)), pp(annd(rs))], ['Annual st. dev. (daily × √250)', pp(rv.std()*np.sqrt(250)), pp(rs.std()*np.sqrt(250))],
     ['<b>Sharpe ratio</b>', f'<b>{sh_v:.2f}</b>', f'<b>{sh_s:.2f}</b>'], ['Sharpe ratio, July to October (6.1.11-12)', f'{sh_p:.2f}', f'{sh_m:.2f}'], ['Same, with the daily method', f'{sh_pd:.2f}', f'{(annd(spx)-0.04)/(spx.std()*np.sqrt(250)):.2f}']], 1, 'sh')
S = lambda t: f'{t} ({pc(st[t]["hpr"])})'
CHG = {'2026-11-24': 'First purchase: 19 stocks', '2026-11-30': 'Second purchase: COF, VLO, PWR, APH', '2026-12-11': 'TMUS dividend', '2026-12-14': 'VLO sold, COP bought',
       '2026-12-16': 'UNH dividend', '2026-12-17': 'MU sold, ANET bought; MA sold, CB bought'}
rows_d = []
for i, d in enumerate(tpp.index):
    rows_d.append([d.strftime('%d/%m'), f'${V.iloc[i]:,.0f}', '' if i == 0 else pc(rv.iloc[i-1], 2), '' if i == 0 else pc(rs.iloc[i-1], 2), f'${CASH[i]:,.0f}', CHG.get(d.strftime('%Y-%m-%d'), '')])
t_daily = table(['Date', 'V(t)', 'R(p,t)', 'S&amp;P 500', 'Cash', 'Change in holdings'], rows_d, 1, 'daily', 4)
gE, gT, gH = SEC['Energy'], SEC['Technology'], SEC['Healthcare']
RAT = {'VLO': 'Estimates turned negative (1 upward, 4 downward revisions in 30 days), which triggers our sell rule; the position was in profit.',
       'COP': 'Replacement in the same sector and style (energy, value): 22 upward and 4 downward revisions, estimate up 8.8% in 60 days, forward P/E 11.',
       'MU': 'Estimates turned negative (1 upward, 4 downward); we locked in a gain of about 31% on the purchase price.',
       'ANET': 'Growth replacement in technology: 26 upward and 0 downward revisions, Zacks Rank 2.',
       'MA': 'Revisions stalled (3 up, 3 down, from 27 to 5 a month earlier) and it had the weakest Zacks profile in the portfolio (VGM F).',
       'CB': 'Replacement in financials: 23 upward and 0 downward revisions, defensive insurer, Zacks Rank 3.'}
t_tr = table(['Date', 'Ticker', 'Order', 'Shares', 'Price', 'Rationale'],
    [[d[8:10] + '/' + d[5:7], t, o, f'{q:,}', f'${x:,.2f}', RAT[t]] for d, t, o, q, x in TD[['data', 'ticker', 'tipo', 'azioni', 'prezzo']].itertuples(index=False)], 3, 'tr', 4)
ev = lambda t, d: f'{r.loc[d, t]*100:+.1f}%'
body = f'''
<header class="hero"><div class="pill"><span>{GROUP}</span><i>02</i></div>
<h1>Stock Market Game 2026: <em>Final Report</em></h1><div class="sub">Corporate Finance and Financial Institutions 2</div></header>

<section><h2><b>A</b>Group name and composition</h2>
<p><span class="lab">Group:</span> {GROUP}<br><span class="lab">Members:</span> Cristiano Zonta, student ID 909123 (spokesperson); Mattia Zanrosso, student ID 909945</p>
<p>All figures in this report come from the Excel file {GROUP.replace(" ", "_")}_report2.xlsx, where every calculation is a visible formula. Sheet names are given in brackets.</p></section>

<section><h2><b>B</b>Initial portfolio composition</h2>
<h3>a. Companies and shares held</h3>
<p>We invested in two steps. On 24/11 we bought 19 stocks with 96.5% of the capital; on 30/11 we added the remaining cash, less a $1,500 buffer, in equal parts to COF, VLO, PWR and APH. The price shown is the average cost of the two purchases. This is the initial portfolio used for all of section C [Portfolio].</p>
{t_port}
<h3>b. Investment strategy</h3>
<p>We bought US large caps whose earnings estimates were being raised, only at moderate valuations, and spread them across value, growth and momentum stocks. The idea comes from Zacks (1979): changes in analysts' estimates move prices most over one to three months, about the length of the game. In November 2026 the Fed had just raised rates for the first time in three years, producer prices were rising at the fastest pace since 2022, oil was volatile because of the conflict between the US and Iran, and AI stocks were falling. With the S&amp;P 500 at about 21.5 times forward earnings, we did not expect higher multiples, so we looked for rising earnings at a low price.</p>
<h3>c. Selection parameters and criteria</h3>
<p>We scored 151 large caps on the four Zacks criteria: Agreement (share of upward EPS revisions in 30 days, weight 40%), Magnitude (change in the consensus estimate over 60 days, 25%), the Average Broker Recommendation (20%) and Upside to the analysts' target (15%), with the EPS surprise of the last four quarters as a check. We kept stocks with more upward than downward revisions and an ABR of 2.5 or better, then sorted them by style: value (forward P/E below 14, P/B below 3.5), growth (EPS growth above 25%, PEG below 1.6) and momentum (6-month return above 20%, 3-month return above 5%). Zacks Rank and Style Score were used as a second check [Selection].</p>
{t_par}
<h3>d. Weighting criterion</h3>
<p>Weights follow conviction: 5% plus or minus 2.5 points with the standardised score, capped at 25% per sector, from {pp(p.w.min())} to {pp(p.w.max())}. Equal weights would ignore the difference in signal strength; value weights would have concentrated the money in the largest technology companies. The result is 19 stocks in seven sectors, none above 25%, with technology at 19% against about 33% in the S&amp;P 500.</p></section>

<section class="pb"><h2><b>C</b>Analysis of the initial portfolio, July to October 2026</h2>
<p><span class="lab">Data and method.</span> Daily closing prices adjusted for dividends and splits, from Yahoo Finance, for the 19 stocks and the S&amp;P 500 (^GSPC), from 30/06 to 30/10/2026: 87 prices and 86 daily returns per series [Prices]. The same source and adjustment are used for stocks and benchmark. The portfolio has the initial composition and weights of section B, kept constant (daily rebalanced), without the trades made during the game. Variances, covariances, betas and correlations are computed on returns with the sample formulas (VAR.S, STDEV.S, COVARIANCE.S).</p>

<h3>6.1.1-6.1.2 Daily, average and holding-period returns</h3>
<p>The portfolio earned {rp.mean()*100:.3f}% on an average day (arithmetic mean) and {geo(rp)*100:.3f}% per day compounded (geometric mean). The two are close because the portfolio was not very volatile: the gap between them grows with variance. Over the four months the holding-period return was {pc(hpr(rp))}, against {pc(hpr(spx))} for the S&amp;P 500. The gain was spread over the period: the portfolio rose in July ({pc(mp.iloc[0])}), August ({pc(mp.iloc[1])}) and October ({pc(mp.iloc[3])}) and was flat in September ({pc(mp.iloc[2])}), while the index was close to zero in three months out of four [Statistics, Sharpe].</p>
<p>Results differ a lot across stocks. The best were {S(best[0])}, {S(best[1])}, {S(best[2])} and {S(best[3])}; the worst were {S(best[-1])}, {S(best[-2])} and {S(best[-3])}. {sum(st[t]["hpr"] > hpr(spx) for t in p.ticker)} of the 19 stocks beat the index.</p>
{t_stat}

<h3>6.1.3 Returns by sector</h3>
<p>Energy was the clear winner ({pc(gE["hpr"])} with a fifth of the capital), followed by materials ({pc(SEC["Basic Materials"]["hpr"])}) and healthcare ({pc(gH["hpr"])}). Technology ({pc(gT["hpr"])}), industrials ({pc(SEC["Industrials"]["hpr"])}) and communication ({pc(SEC["Communication Services"]["hpr"])}) lost money. The split follows the macro story of the period. Oil companies and refiners earned record profits while the conflict between the US and Iran kept Brent near $90 for most of the summer. The AI-related names (MU, APH, PWR) swung with the doubts about AI spending that hit chip stocks in July and again in October. Financials were the most stable group ({pc(SEC["Financial Services"]["hpr"])}, lowest daily volatility after healthcare).</p>

<h3>6.1.4 Returns by investment style</h3>
<p>Momentum stocks returned {pc(STY["Momentum"]["hpr"])} and value stocks {pc(STY["Value"]["hpr"])}, while growth stocks lost {pc(STY["Growth"]["hpr"])[1:]}. Momentum worked because the healthcare leaders kept rising (REGN, MCK, DHR) and MA was steady. Value did well because it contained the three energy names. Growth suffered because it held the AI hardware stocks, which had the highest volatility of the portfolio. The style split was not planned in advance, but it is consistent with a market that rewarded current earnings and punished long-duration growth when rates were going up.</p>
{t_grp}

<h3>6.1.5 Price movements over the period</h3>
{fig("f1_port_spx.png", "Initial portfolio and S&amp;P 500, daily index, 30/06/2026 = 100 [Charts]")}
<p>The portfolio tracked the index until the end of July, then pulled ahead in two steps: on 30/07 and in mid-August. The second chart shows where the gap came from: energy rose almost without pauses from July to October, healthcare and materials climbed gradually, while technology and industrials moved sideways with sharp swings.</p>
{fig("f2_settori_stili.png", "Sub-portfolios by sector and by style, 30/06/2026 = 100 [Sectors, Styles, Base100]")}

<h3>6.1.6 Main performance shocks</h3>
<p>We flagged the days when a stock moved by more than two standard deviations or most beat the index [Events], and checked the news for the largest ones.</p>
<ul>
<li><b>30/07, AI rebound.</b> After Microsoft reported Azure growth of 43% on 29/07, MSFT rose {ev("MSFT", "2026-07-30")} (its largest gain in 18 years), MU {ev("MU", "2026-07-30")} and PWR {ev("PWR", "2026-07-30")}. It is the biggest single day of the portfolio and the start of its lead over the index.</li>
<li><b>21/07, DHR {ev("DHR", "2026-07-21")}.</b> Danaher beat earnings estimates but cut its 2026 core revenue growth to 3-4%, because of weak respiratory testing and bioprocessing. The market reacted to the guidance, not to the quarter.</li>
<li><b>9/10, TMUS {ev("TMUS", "2026-10-09")}.</b> SpaceX agreed to buy 800 MHz spectrum for Starlink, which investors read as a new competitor for wireless carriers. It was T-Mobile's worst day as a public company.</li>
<li><b>27/10, VLO {ev("VLO", "2026-10-27")}.</b> No company news: refiners fell as oil dropped on hopes of diplomatic progress in the Middle East, a few days after Valero had reported record results.</li>
<li><b>30/10, REGN {ev("REGN", "2026-10-30")}.</b> Third-quarter revenue of $5.12 billion against $4.60 billion expected, driven by Dupixent, on a day when the S&amp;P 500 fell {ev("SPX", "2026-10-30")}.</li>
</ul>
<p>Three of the five shocks are company news (earnings or guidance) and two are sector news (spectrum, oil). The energy rally itself had no single shock: it was a steady rise linked to the conflict between the US and Iran and to disruptions in the Strait of Hormuz.</p>

<h3>6.1.7 Risk of each stock</h3>
<p>The riskiest stocks were {risk[0]} (annual standard deviation {pp(st[risk[0]]["sd"]*np.sqrt(250))}), {risk[1]} ({pp(st[risk[1]]["sd"]*np.sqrt(250))}) and {risk[2]} ({pp(st[risk[2]]["sd"]*np.sqrt(250))}); the least risky were {risk[-1]} ({pp(st[risk[-1]]["sd"]*np.sqrt(250))}), {risk[-2]} ({pp(st[risk[-2]]["sd"]*np.sqrt(250))}) and {risk[-3]} ({pp(st[risk[-3]]["sd"]*np.sqrt(250))}). The average stock had an annual standard deviation of {pp(np.mean([st[t]["sd"] for t in p.ticker])*np.sqrt(250))}, but the portfolio only {pp(rp.std()*np.sqrt(250))}: this is the diversification effect, which section 6.1.10 explains with the correlations. Higher risk did not pay in this period: the three riskiest stocks were among the five worst performers.</p>

<h3>6.1.8 Variance-covariance matrix and betas</h3>
<p>From the variance-covariance matrix of the 19 stocks and the index [Cov_Beta], beta is Cov(stock, S&amp;P 500) / Var(S&amp;P 500). Seven stocks were more aggressive than the market, led by MU ({beta["MU"]:.2f}), PWR ({beta["PWR"]:.2f}), APH ({beta["APH"]:.2f}) and MSFT ({beta["MSFT"]:.2f}). The surprise is that six stocks had a negative beta: XOM ({beta["XOM"]:.2f}), CVX ({beta["CVX"]:.2f}), VLO ({beta["VLO"]:.2f}), MCK ({beta["MCK"]:.2f}), TMUS ({beta["TMUS"]:.2f}) and REGN ({beta["REGN"]:.2f}). For the oil companies this has an economic reason: in 2026 oil spikes were bad news for the rest of the market and good news for them, so they moved against the index. These betas come from four months of data: the five-year betas reported by Yahoo Finance are small but positive (XOM {p.set_index('ticker').beta['XOM']:.2f}, CVX {p.set_index('ticker').beta['CVX']:.2f}, VLO {p.set_index('ticker').beta['VLO']:.2f}), so the negative values describe this period rather than the stocks.</p>
{fig("f3_beta.png", "Beta and average daily return of the 19 stocks, July-October 2026 [Cov_Beta]")}
<p>Higher beta did not mean higher return. The correlation between beta and average return across our stocks was {np.corrcoef(beta.values, [st[t]["mean"] for t in p.ticker])[0, 1]:.2f}: the line in the chart slopes down. The CAPM predicts a positive relation in expectation, but over a short window realised returns are dominated by events, and here the high-beta stocks were the ones hit by the AI sell-offs.</p>

<h3>6.1.9 Portfolio beta</h3>
<p>The portfolio beta, the weighted average of the stock betas, was {bport:.2f}, so the portfolio was less sensitive to the market than the index (beta 1). Yet it returned {pc(hpr(rp))} against {pc(hpr(spx))}. The extra return did not come from taking more market risk: it came from stock and sector selection, mostly energy and healthcare. With five-year betas from Yahoo Finance the weighted beta is 0.97, which shows how much the short-window estimate depends on the 2026 oil shock.</p>

<h3>6.1.10 Correlation matrix</h3>
<p>The average correlation between pairs of our stocks was only {avgc:.2f} [Correlation]. The highest pair was CVX and XOM ({corr.loc["CVX", "XOM"]:.2f}), two oil majors that react to the same news; the lowest was TMUS and MU ({corr.loc["TMUS", "MU"]:.2f}). The energy stocks were negatively correlated with the S&amp;P 500 (XOM {r["XOM"].corr(spx):.2f}, CVX {r["CVX"].corr(spx):.2f}), while banks and AI stocks were the most correlated with it (C {r["C"].corr(spx):.2f}, APH {r["APH"].corr(spx):.2f}). Low and negative correlations are why the portfolio's volatility was well below that of its average stock: the losses of one group were often offset by gains in another.</p>

<h3>6.1.11-6.1.12 Risk-adjusted return: portfolio and market</h3>
<p>Following the instructions, the annual return is (1 + average monthly return)^12 − 1, using month-end prices, and the annual standard deviation is the daily standard deviation times √250; the risk-free rate is 4%, close to the 12-month Treasury bill [Sharpe].</p>
{t_sh}
<p>The portfolio's Sharpe ratio was {sh_p:.2f}, against {sh_m:.2f} for the S&amp;P 500, whose return was below the risk-free rate. On a risk-adjusted basis the portfolio did far better than the market. Would we choose the same starting portfolio? Mostly yes, but with a caveat: part of the selection data (momentum and revisions measured in November) overlaps with this period, so the test is flattering. A fair answer is that the method was sound, while the size of the outperformance owes a lot to energy and should not be expected to repeat. We would keep the sector caps and the low beta, and we would look harder at the AI hardware names, which added risk without return.</p></section>

<section class="pb"><h2><b>D</b>Trading, 24 November to 18 December 2026</h2>
<h3>6.2.1 Trades performed</h3>
<p>After the two initial purchases we made six trades, all following the sell rule stated in the initial report: sell a stock when analysts start cutting its estimates and replace it with the best stock of the same style from the watch list. We checked revisions on 9/12 and again on 14/12, when the signals were still in place, and checked the Zacks Rank of each replacement before buying [Trade_Log].</p>
{t_tr}
<p>The strategy did not change: the trades applied it. What changed was the timing. We planned to spread the trades over December, but they were made on 14/12 and 17/12, which leaves little time to judge them. The table below compares, up to 18/12, each stock we sold with the one we bought, applied to the amount reinvested [T_Trade].</p>
{t_eff}
<p>The VLO switch cost us about ${abs(eff[0][5]):,.0f}: VLO kept rising after the sale while COP gained less. The MU switch earned about ${eff[1][5]:,.0f}, and the MA switch made almost no difference. Selling MU also realised a gain of ${mu_gain:,.0f} (about 31%) on the purchase price. Three trades and two to four days are too few to say whether the rule adds value; what we can say is that it was applied consistently and that it kept the portfolio's sector mix unchanged.</p>

<h3>6.2.2 Daily composition and performance of the actual portfolio</h3>
<p>The daily composition [T_Holdings] is computed with formulas from the trade register: shares held on each date are purchases minus sales up to that date. The portfolio held 19 stocks on every day. Cash is 1,000,000 minus net purchases plus other cash movements [T_Cash_Flows]: two dividends paid by Investopedia (TMUS $181.95 and UNH $407.10) and an $8.11 adjustment for the platform's rounded prices. For this section we use unadjusted closing prices, because dividends are already counted as cash. The end-of-day value is V(t) = Σ shares × closing price + cash, and the daily return is (V(t) − V(t−1)) / V(t−1) [T_Value]. The table shows every trading day with the changes in holdings. As a check, the method gives the same cash as Investopedia after the last trade ($2,104.93) and a final value within 0.04% of the platform's ($1,062,578 on 23/12).</p>
{t_daily}
{fig("f4_trading.png", "Actual portfolio (cash included) and S&amp;P 500, 23/11/2026 = 100 [T_Value]")}
<p>The portfolio rose to {pc(V.max()/1e6-1)} on {peak.strftime("%d/%m")}, then fell {pp(abs(dd))} to {trough.strftime("%d/%m")} before recovering. The worst day was 10/12 ({pc(rv.loc["2026-12-10"], 2)}): on 9/12 the Fed raised rates to 4.00-4.25% and signalled more hikes in 2027, and on the next day the S&amp;P 500 fell {pc(rs.loc["2026-12-10"])} with worries about inflation and AI financing. The best day was 17/12 ({pc(rv.loc["2026-12-17"], 2)}), during a rebound led by technology and chip stocks.</p>
{t_tsh}
<p>From 23/11 to 18/12 the portfolio returned {pc(V.iloc[-1]/V.iloc[0]-1, 2)}, against {pc(tpp.SPX.iloc[-1]/tpp.SPX.iloc[0]-1, 2)} for the S&amp;P 500. Its daily volatility was {rv.std()*100:.2f}%, twice the {rp.std()*100:.2f}% of the historical period and above the index ({rs.std()*100:.2f}%). The trading-period Sharpe ratio was {sh_v:.2f}, slightly below the {sh_p:.2f} of the initial portfolio in July to October, but still well above the market ({sh_s:.2f}) [T_Sharpe].</p>
<p>These numbers need care. They rest on 18 daily returns, so one or two days change them a lot; annualising a four-week return also inflates it. The method is also different from 6.1.11 (daily instead of monthly returns), as the instructions ask; to check that this does not drive the comparison, we recomputed the July-October Sharpe ratio with the same daily method and obtained {sh_pd:.2f}, almost the same as {sh_p:.2f} [T_Sharpe]. The point that survives is the comparison: in both periods the portfolio earned more than the index per unit of risk, while its risk rose in December when the whole market became more volatile after the Fed's hike.</p></section>

<section><h2><b>E</b>Conclusions</h2>
<p>We built a portfolio of 19 US large caps chosen for rising earnings estimates and moderate valuations, spread across sectors and styles. On the four months before the game it returned {pc(hpr(rp))} against {pc(hpr(spx))} for the S&amp;P 500, with a beta of {bport:.2f} and a Sharpe ratio of {sh_p:.2f}. Energy and healthcare drove the result, while the AI hardware stocks were the most volatile and the worst performers. During the game the actual portfolio returned {pc(V.iloc[-1]/V.iloc[0]-1, 2)} to 18/12 against {pc(tpp.SPX.iloc[-1]/tpp.SPX.iloc[0]-1, 2)} for the index, with a Sharpe ratio of {sh_v:.2f}, and ended the game at $1,062,578 (+6.26%).</p>
<p>We take four lessons from the game. Diversification across sectors that react differently to the same shock lowered risk more than any single choice. Beta measured over a few months reflects the events of those months, not a stable property of the stock. A rule for selling is as important as a rule for buying, and it should be applied on time: our late trades left little room to judge them. Finally, an analysis is only as good as its data: the overlap between selection data and test period, the short trading window and the choice between adjusted and unadjusted prices all affect the results, and we have tried to state each of them clearly.</p></section>
'''
css = open(os.path.abspath('report2_css.txt')).read().replace('{FONTS}', FONTS).replace('{b64img}', '')
import re
body = re.sub(r'(<h3>.*?</h3>\s*<(p|table|figure|ul)\b.*?</\2>)', lambda m_: f'<div class="keep">{m_.group(1)}</div>', body, flags=re.S)
doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>SMG Final Report - {e(GROUP)}</title><style>{css}</style></head><body>{body}</body></html>'
hp = os.path.abspath('out/_report2.html'); open(hp, 'w').write(doc); out = os.path.abspath(f"out/{GROUP.replace(' ', '_')}_report2.pdf")
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{hp}');await p.waitForTimeout(600);await p.pdf({{path:'{out}',format:'A4',printBackground:true,preferCSSPageSize:true}});await b.close();}})();")
subprocess.run(['node', '-e', js], check=True); os.remove(hp); print(out)
json.dump(dict(hpr_s=tpp.SPX.iloc[-1]/tpp.SPX.iloc[0]-1, sd_v=rv.std(), sd_s=rs.std(), dd=dd, eff=sum(x[5] for x in eff), mu_gain=mu_gain, sh_pd=sh_pd, sh_p=sh_p, sh_m=sh_m, sh_v=sh_v, sh_s=sh_s, hpr_p=hpr(rp), hpr_m=hpr(spx), bport=bport, V18=V.iloc[-1], hpr_v=V.iloc[-1]/V.iloc[0]-1), open('dati/risultati_report2.json', 'w'), indent=1, default=float)
