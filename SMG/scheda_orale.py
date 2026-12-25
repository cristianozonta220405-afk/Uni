"""Scheda di preparazione all'orale (PDF), stesso stile del report."""
import os, json, html, subprocess
FONTS = os.path.abspath('assets/fonts'); RJ = json.load(open('dati/risultati_report2.json')); e = html.escape
pc = lambda x, d=1: f'{x*100:+.{d}f}%'
NUM = [('Initial portfolio HPR, Jul-Oct', pc(RJ['hpr_p']), 'S&P 500: ' + pc(RJ['hpr_m'])), ('Sharpe ratio, Jul-Oct (monthly method)', f"{RJ['sh_p']:.2f}", f"S&P 500: {RJ['sh_m']:.2f}"),
       ('Same Sharpe with daily method', f"{RJ['sh_pd']:.2f}", 'robustness check'), ('Portfolio beta, Jul-Oct', f"{RJ['bport']:.2f}", '5-year Yahoo beta: 0.97'),
       ('Average correlation between stocks', '0.05', 'max CVX-XOM 0.86, min TMUS-MU -0.42'), ('Daily st. dev. portfolio, Jul-Oct', '0.85%', 'annual 13.4%; average stock about 35%'),
       ('Best sector / worst sector', 'Energy +46.9%', 'Technology -7.6%'), ('Styles', 'Momentum +38.4%, Value +22.6%', 'Growth -3.6%'),
       ('Actual portfolio return, 23/11-18/12', pc(RJ['hpr_v'], 2), 'S&P 500: ' + pc(RJ['hpr_s'], 2)), ('Sharpe ratio, trading period', f"{RJ['sh_v']:.2f}", f"S&P 500: {RJ['sh_s']:.2f}"),
       ('Daily st. dev., trading period', f"{RJ['sd_v']*100:.2f}%", f"S&P 500: {RJ['sd_s']*100:.2f}%"), ('Worst day / drawdown', '10/12: -3.35% (Fed hike)', f"peak 3/12 to 15/12: {RJ['dd']*100:.1f}%"),
       ('Trades', '6 (3 sells, 3 buys)', 'VLO>COP 14/12; MU>ANET, MA>CB 17/12'), ('Effect of the switches to 18/12', f"${RJ['eff']:+,.0f}", f"gain realised on MU: ${RJ['mu_gain']:,.0f}"),
       ('Final cash / dividends', '$2,104.93', 'TMUS $181.95, UNH $407.10'), ('Game result', '$1,062,578 (+6.26%)', 'rank 4 of 18 (not graded)')]
t_num = '<table><tbody><tr class="h"><th>What</th><th>Number</th><th>Context</th></tr>' + ''.join(f'<tr><td>{a}</td><td class="b">{b}</td><td class="g">{c}</td></tr>' for a, b, c in NUM) + '</tbody></table>'
QA = [
('Strategy and selection', 'Cristiano', [
 ('What was your investment strategy?', 'We bought US large caps whose earnings estimates were being raised by analysts, only at moderate valuations, and spread them across value, growth and momentum stocks and seven sectors.', 'Compravamo aziende su cui gli analisti alzavano le stime degli utili, ma solo se non care, e le abbiamo diversificate per stile e settore.'),
 ('Why earnings revisions?', 'Zacks showed that changes in analysts\' estimates are the strongest driver of prices over one to three months, which is about the length of the game. It is the logic behind the Zacks Rank.', 'Le revisioni delle stime muovono i prezzi nel breve periodo: è il principio dello Zacks Rank visto a lezione.'),
 ('Why was it suited to November 2026?', 'The Fed had started raising rates, inflation was high, oil was volatile because of the US-Iran conflict and AI stocks were falling. With the S&P at 21.5 times earnings, we did not expect higher multiples, so we wanted rising earnings at a low price.', 'Con tassi in salita le valutazioni non crescono: i prezzi devono seguire gli utili. Quindi utili in crescita e P/E basso.'),
 ('How did you select the stocks?', 'We scored 151 large caps on the four Zacks criteria: Agreement 40%, Magnitude 25%, broker recommendation 20%, Upside 15%, with the earnings surprise as a check. Then we sorted them by style with P/E, P/B, PEG and momentum rules, and checked Zacks Rank and Style Score.', 'Abbiamo ricostruito lo Zacks Rank con dati Yahoo (punteggio), poi filtri per stile. Foglio Selection.'),
 ('What is the PEG ratio?', 'P/E divided by expected earnings growth. Below 1 means you pay little for the growth; we required PEG below 1.6 for growth stocks.', 'P/E diviso la crescita attesa degli utili: tiene conto del fatto che le aziende che crescono valgono di più.'),
 ('Why conviction weights and not equal or value weights?', 'Equal weights ignore the strength of the signal; value weights would have put most of the money into the largest technology companies, against our strategy. We used 5% plus or minus 2.5 points by score, with a 25% sector cap.', 'Pesi da 2,6% a 8,3%: più peso ai titoli con punteggio migliore, ma senza concentrare troppo.'),
 ('How did you diversify?', '19 stocks in seven sectors, no sector above 25%, only three technology stocks. We chose sectors that react differently to the same shock: energy gains when oil spikes, which hurts the rest of the market.', 'Energia come "assicurazione" contro lo shock del petrolio; sanità difensiva.'),
]),
('Analysis July-October (6.1)', 'Mattia', [
 ('Why are arithmetic and geometric averages different?', 'The arithmetic mean is the typical day; the geometric mean is the compounded daily return actually earned. The geometric is always lower, and the gap grows with volatility. Ours: 0.156% vs 0.153% per day, close because the portfolio had low volatility.', 'La media geometrica tiene conto della capitalizzazione: è sempre ≤ dell\'aritmetica.'),
 ('Which prices did you use and why?', 'Dividend-adjusted closes from Yahoo Finance for stocks and S&P 500, as the instructions and the tutor recommend, so returns include dividends and the method is the same for all series.', 'Adjusted Close di Yahoo, stessa fonte per titoli e indice. Scritto nel foglio Index.'),
 ('Why did energy do so well?', 'Oil companies and refiners had record profits while the US-Iran conflict and the Hormuz disruptions kept Brent near $90 for most of the summer. It was a steady rise, not one shock.', 'Il conflitto USA-Iran ha tenuto alto il petrolio: utili record per CVX, XOM, VLO.'),
 ('Why did growth lose money?', 'Our growth bucket held the AI hardware stocks (MU, APH, PWR), which were hit by doubts about AI spending in July and October and were the most volatile stocks.', 'I titoli legati all\'IA sono stati colpiti dai cali del settore.'),
 ('Give an example of a performance shock.', 'On 30/07 Microsoft reported Azure growth of 43%: MSFT rose 15.5%, its best day in 18 years, and Micron 18%. On 9/10 T-Mobile fell 13% after SpaceX bought spectrum for Starlink.', 'Due esempi da ricordare bene, con la causa.'),
 ('Why do variance and beta use returns and not prices?', 'Risk is the variability of returns: prices have different levels and trends, so their variance would not be comparable across stocks or meaningful as risk.', 'Il rischio è quanto oscillano i rendimenti, non i prezzi.'),
 ('Why VAR.S and not VAR.P?', 'We have a sample of 86 daily returns, not the whole population, so the sample formula with n-1 is the right estimator.', 'Campione, non popolazione: si divide per n-1.'),
 ('How did you compute beta?', 'Beta = Cov(stock, S&P 500) / Var(S&P 500), from the variance-covariance matrix of daily returns. The portfolio beta is the weighted average of the betas: 0.73.', 'Foglio Cov_Beta: ultima colonna della matrice diviso la varianza del mercato.'),
 ('Why do some stocks have a negative beta?', 'In 2026 oil spikes were bad for the market and good for oil companies, so XOM, CVX and VLO moved against the index. It is a feature of these four months: their five-year betas are positive (0.14 to 0.55).', 'Domanda probabile! Il beta su 4 mesi riflette gli eventi di quei mesi.'),
 ('Does higher beta mean higher return here?', 'No: the correlation between beta and average return was -0.66. Over a short window realised returns are driven by events, and our high-beta stocks were the ones hit by the AI sell-offs. CAPM is about expected returns.', 'Il CAPM parla di rendimenti attesi, non di quelli realizzati in 4 mesi.'),
 ('Why is portfolio risk so much lower than the stocks\' risk?', 'Diversification: the average correlation between our stocks was only 0.05, and energy was negatively correlated with the market, so losses in one group were often offset by gains in another.', 'Annual st. dev. portafoglio 13,4% contro circa 35% del titolo medio.'),
 ('How did you compute the Sharpe ratio?', 'As the instructions say: annual return = (1 + average monthly return)^12 - 1 from month-end prices; annual st. dev. = daily st. dev. times √250; risk-free 4%. Portfolio 3.23, S&P 500 -0.06.', 'Foglio Sharpe. √250 = giorni di borsa in un anno.'),
 ('Would you choose the same portfolio again?', 'Mostly yes, but the test is flattering: part of the selection data overlaps with July-October, and the result depends a lot on energy. We would keep sector caps and low beta, and be stricter on the AI hardware names.', 'Ammettere il limite (look-ahead bias) fa guadagnare punti.'),
]),
('Trading (6.2)', 'Cristiano', [
 ('What trades did you make and why?', 'Six trades following our sell rule: when analysts start cutting a stock\'s estimates, sell it and buy the best watch-list stock of the same style. VLO to COP on 14/12; MU to ANET and MA to CB on 17/12.', 'Regola già scritta nel report 1: coerenza con la strategia.'),
 ('Did your strategy change?', 'No, the trades applied it. What we would change is timing: the trades came late, so there are only two to five days to judge them.', 'Ammettere che i trade sono arrivati tardi.'),
 ('Did the trades work?', 'Up to 18/12 the switches added about $3,650: MU to ANET helped, VLO to COP cost money because VLO kept rising, MA to CB made no difference. Selling MU also realised a gain of about $24,000. Too few days to draw conclusions.', 'Foglio T_Trade.'),
 ('Why did you invest in two steps?', 'On 24/11 we invested 96.5%; on 30/11 we added the remaining cash, less a $1,500 buffer, to the four best-scoring stocks outside healthcare, so the sector cap still held. Both purchases form the initial portfolio.', 'La seconda tranche era annunciata nel report 1.'),
]),
('Trading portfolio and Excel (6.2.2)', 'Mattia', [
 ('How did you compute the daily portfolio value?', 'V(t) = sum of shares actually held times closing price, plus cash. Shares on each day come from SUMIFS on the trade log (purchases minus sales up to that date), so the composition changes automatically after each trade.', 'Fogli T_Holdings e T_Value. Mostrare la formula SUMIFS.'),
 ('Why unadjusted prices in 6.2 but adjusted in 6.1?', 'In 6.2 we value the real account: dividends were paid in cash by Investopedia, so we add them to cash. Using adjusted prices as well would count them twice.', 'Domanda "da tutor": risposta precisa = niente doppio conteggio.'),
 ('How do you know your numbers are right?', 'We reconciled with Investopedia: our cash after the last trade is exactly $2,104.93, and our value on 23/12 is within 0.04% of the platform\'s $1,062,578. The Checks sheet has 14 automatic tests.', 'Foglio Checks: tutto TRUE.'),
 ('Why is the trading-period Sharpe so high, and is it reliable?', 'It is 3.01 against 0.53 for the index, but it rests on only 18 daily returns and annualising four weeks inflates it. The robust point is the comparison: in both periods we earned more than the market per unit of risk.', 'Non difendere il numero: difendere il confronto.'),
 ('Why compare 3.01 with 3.23 if the methods differ?', 'The instructions use monthly returns in 6.1 and daily in 6.2. We recomputed July-October with the daily method: 3.25, so the method does not drive the comparison.', 'Controllo di robustezza nel foglio T_Sharpe.'),
 ('What happened on 10/12?', 'On 9/12 the Fed raised rates to 4.00-4.25% and signalled more hikes; on 10/12 the S&P 500 fell 2.9% and our portfolio 3.35%.', 'Il giorno peggiore del periodo.'),
 ('Why was volatility higher in December?', 'The whole market became more volatile after the Fed hike and the AI worries: our daily st. dev. went from 0.85% to 1.70%, the S&P 500 to 1.38%.', 'Il rischio è salito per tutto il mercato.'),
])]
qa_html = ''
for sec, who, items in QA:
    qa_html += f'<h2>{sec} <span class="who">{who}</span></h2>'
    for q, a, it in items: qa_html += f'<div class="qa"><p class="q">{e(q)}</p><p class="a">{e(a)}</p><p class="it">{e(it)}</p></div>'
XL = [('Index', 'List of sheets, colour legend, data sources'), ('Portfolio', 'Shares, average cost, weights (=I/total), sector and style allocation'),
      ('Selection / Watchlist', 'P/E, P/B, PEG, ABR, revisions, Zacks Rank, VGM, score'), ('Prices / Returns', 'Adjusted closes; r(t) = (P(t)-P(t-1))/P(t-1); portfolio = SUMPRODUCT(weights, returns)'),
      ('Statistics', 'AVERAGE, geometric = (1+HPR)^(1/T)-1, HPR = PRODUCT(1+r)-1, VAR.S, STDEV.S, ×SQRT(250)'), ('Sectors / Styles', 'Sub-portfolio returns: SUMPRODUCT on the group / SUMIF of weights'),
      ('Events', 'Best and worst days, excess return over S&P 500, days beyond ±2σ, news'), ('Cov_Beta', 'COVARIANCE.S matrix; beta = Cov(i,M)/Var(M); portfolio beta = SUMPRODUCT(weights, betas); scatter chart'),
      ('Correlation', 'CORREL matrix with colours; average, max, min correlation'), ('Sharpe', 'Month-end prices (INDEX/MATCH), monthly returns, (1+Rm)^12-1, σ×√250, Sharpe'),
      ('Trade_Log', 'All 29 orders with price and rationale (source for 6.2)'), ('T_Holdings', 'Shares held each day = SUMIFS(Buy) - SUMIFS(Sell) up to the date; cash'),
      ('T_Value / T_Sharpe', 'V(t) = SUMPRODUCT(shares, prices) + cash; daily returns; Sharpe; reconciliation'), ('T_Trade / Checks', 'Effect of each switch; 14 automatic tests, all TRUE')]
t_xl = '<table><tbody><tr class="h"><th>Sheet</th><th>What to show</th></tr>' + ''.join(f'<tr><td class="b">{a}</td><td>{b}</td></tr>' for a, b in XL) + '</tbody></table>'
body = f'''
<header class="hero"><div class="pill"><span>ZZ Capital</span><i>Oral</i></div><h1>Preparazione all'orale: <em>Stock Market Game</em></h1>
<div class="sub">Domande e risposte in inglese da dire all'orale · spiegazione semplice in italiano sotto ogni risposta</div></header>
<h2>Come usarla</h2>
<p>Il tutor ha scritto che <b>ogni membro</b> deve saper spiegare strategia, parametri di selezione e formule Excel. Dividetevi le parti come indicato (Cristiano: strategia e trading; Mattia: analisi e Excel), ma leggete tutto entrambi. Tenete aperti il report e l'Excel: se vi chiedono una formula, cliccate sulla cella e mostratela.</p>
<h2>Presentazione in un minuto <span class="who">Cristiano</span></h2>
<p class="pitch">"We are ZZ Capital. Our strategy was to buy US large caps whose earnings estimates were being raised, at moderate valuations, spread across value, growth and momentum and across seven sectors. On July to October our initial portfolio returned 14% against 1% for the S&amp;P 500, with a beta of 0.73 and a Sharpe ratio of 3.23, mainly thanks to energy and healthcare. During the game we made six trades with one rule: sell when analysts start cutting estimates. From 23 November to 18 December the actual portfolio returned 4.3% against 0.9% for the index. The main limits are the short trading window and the overlap between our selection data and the test period, which we discuss in the report."</p>
<h2>Numeri da sapere a memoria</h2>{t_num}
{qa_html}
<h2 class="pb">Dove si trova ogni cosa nell'Excel</h2>{t_xl}
<h2>Formule con i nostri numeri</h2>
<ul class="f"><li><b>Daily return:</b> r(t) = (P(t) − P(t−1)) / P(t−1)</li><li><b>Portfolio return:</b> R(p,t) = Σ w(i)·r(i,t)</li>
<li><b>Geometric mean:</b> [Π(1+r)]^(1/T) − 1 → 0.153% per day; <b>HPR</b> = Π(1+r) − 1 → +14.0%</li>
<li><b>Beta:</b> Cov(r(i), R(m)) / Var(R(m)) → portfolio 0.73</li><li><b>Sharpe 6.1:</b> ((1 + 3.29%)^12 − 1 − 4%) / (0.85% × √250) ≈ (47.4% − 4%) / 13.4% ≈ 3.23</li>
<li><b>V(t) 6.2:</b> Σ shares(i,t) × P(i,t) + cash(t); R(p,t) = (V(t) − V(t−1)) / V(t−1)</li><li><b>Sharpe 6.2:</b> ((1 + mean daily)^250 − 1 − 4%) / (daily σ × √250) → 3.01</li></ul>
<h2>Punti deboli e come rispondere</h2>
<ul class="f"><li><b>"Your result is mostly energy."</b> Yes, and we say it: diversification across sectors that react differently to oil was part of the plan, but the size of the gain should not be expected to repeat.</li>
<li><b>"Look-ahead bias."</b> Part of the momentum and revision data used to select the stocks overlaps with July-October; we state it and treat the back-test as an upper bound.</li>
<li><b>"Trades too late."</b> True: we planned to spread them, they came on 14/12 and 17/12. The rule was applied consistently, but there are only a few days to judge.</li>
<li><b>"Negative betas."</b> Period-specific (oil shock); five-year betas are positive.</li>
<li><b>"Sharpe of 3 is unrealistic."</b> Short windows and annualisation inflate it; the comparison with the market is the robust result.</li></ul>
'''
css = f'''
@font-face {{ font-family: InterD; font-weight: 300; src: url("file://{FONTS}/InterDisplay-Light.ttf"); }}
@font-face {{ font-family: Inter; font-weight: 400; src: url("file://{FONTS}/Inter-Regular.ttf"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("file://{FONTS}/Inter-SemiBold.ttf"); }}
@page {{ size: A4; margin: 16mm 17mm 14mm 17mm; }}
body {{ font-family: Inter; font-size: 9.4pt; line-height: 1.5; color: #2B3643; margin: 0; }}
.hero {{ background: #0F1B2A; border-radius: 12px; padding: 20px 24px; color: #F2F5F8; margin-bottom: 18px; }}
.pill {{ display: inline-flex; gap: 8px; border: .6pt solid rgba(255,255,255,.55); border-radius: 20px; padding: 2px 4px 2px 10px; font-size: 7pt; }}
.pill i {{ font-style: normal; background: #F2F5F8; color: #0F1B2A; border-radius: 5px; padding: 0 5px; }}
h1 {{ font-family: InterD; font-weight: 300; font-size: 23pt; margin: 24px 0 6px; }} h1 em {{ font-style: normal; color: #9FC6E6; }} .sub {{ font-size: 8.5pt; color: #C3D2DE; }}
h2 {{ font-family: InterD; font-weight: 300; font-size: 15pt; color: #0F1B2A; margin: 22px 0 10px; break-after: avoid; }}
.who {{ font-family: Inter; font-size: 7.5pt; background: #0F1B2A; color: #fff; border-radius: 10px; padding: 2px 8px; vertical-align: middle; }}
p {{ margin: 0 0 8px; }} .pitch {{ font-family: InterD; font-weight: 300; font-size: 11pt; line-height: 1.45; color: #0F1B2A; border-left: 3px solid #9FC6E6; padding-left: 12px; }}
.qa {{ break-inside: avoid; border-bottom: .5pt solid #E1E5EC; padding: 7px 0 6px; }} .q {{ font-weight: 600; color: #0F1B2A; margin-bottom: 3px; }}
.a {{ margin-bottom: 3px; }} .it {{ color: #3D6A8E; font-size: 8.4pt; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.3pt; margin: 4px 0 8px; break-inside: avoid; }}
tr.h th {{ font-weight: 600; font-size: 7pt; color: #66727F; text-transform: uppercase; letter-spacing: .4px; text-align: left; padding: 0 6px 6px; border-bottom: 1pt solid #0F1B2A; }}
td {{ padding: 4.5px 6px; border-bottom: .5pt solid #E1E5EC; vertical-align: top; }} td.b {{ font-weight: 600; color: #0F1B2A; white-space: nowrap; }} td.g {{ color: #55616E; }}
ul.f {{ margin: 0 0 8px 16px; padding: 0; }} ul.f li {{ margin-bottom: 5px; }} .pb {{ break-before: page; }}
'''
doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'
hp = os.path.abspath('out/_scheda.html'); open(hp, 'w').write(doc); out = os.path.abspath('out/ZZ_Capital_scheda_orale.pdf')
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{hp}');await p.waitForTimeout(500);await p.pdf({{path:'{out}',format:'A4',printBackground:true,preferCSSPageSize:true}});await b.close();}})();")
subprocess.run(['node', '-e', js], check=True); os.remove(hp); print(out)
