"""Builds groupname_report2.xlsx: initial portfolio analysis (section 6.1) and trading period (6.2) with visible formulas.
Conventions: blue = input, black = formula, green = link to another sheet."""
import pandas as pd, datetime as dt, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.chart import LineChart, ScatterChart, PieChart, BarChart, Reference, Series
from openpyxl.chart.trendline import Trendline
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule, CellIsRule
from openpyxl.workbook.defined_name import DefinedName

GROUP = os.environ.get('SMG_GROUP', 'ZZ Capital')
OUT = f"out/{GROUP.replace(' ', '_')}_report2.xlsx"
port = pd.read_csv('dati/portafoglio_iniziale.csv')
prices = pd.read_csv('dati/prezzi_lug_ott.csv', index_col=0, parse_dates=True)
tk = list(port.ticker); n = len(tk); T0 = len(prices); T = T0 - 1
SECTORS = sorted(port.settore.unique()); STYLES = ['Value', 'Growth', 'Momentum']

# ---------- stili ----------
NAVY, LIGHT, GREY = '0F1B2A', 'E6EAF1', 'F3F5F9'
F_IN, F_LINK, F_CALC = Font(name='Aptos', color='2F5D85'), Font(name='Aptos', color='3C7A5A'), Font(name='Aptos', color='0F1B2A')
F_HEAD = Font(name='Aptos', bold=True, color='FFFFFF'); FILL_HEAD = PatternFill('solid', fgColor=NAVY)
FILL_SUB = PatternFill('solid', fgColor=LIGHT); FILL_KEY = PatternFill('solid', fgColor='DCE9F4')
thin = Side(style='thin', color='BFBFBF'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
PCT, PCT4, NUM, USD, DATE = '0.00%', '0.0000%', '0.0000', '$#,##0.00', 'dd/mm/yyyy'

PALETTE = ['0F1B2A', '3D6A8E', '9FC6E6', '5E809C', 'B08D57', '7FA38C', 'C26B5B', '8C8FA6']
def title(ws, text, sub=None):
    ws['A1'] = text; ws['A1'].font = Font(name='Aptos Display', size=18, color=NAVY)
    if sub: ws['A2'] = sub; ws['A2'].font = Font(name='Aptos Mono', size=9, color='4A5868')
    ws.sheet_view.showGridLines = False
def head(ws, row, col, vals):
    for j, v in enumerate(vals):
        c = ws.cell(row, col + j, v); c.font = F_HEAD; c.fill = FILL_HEAD; c.border = BOX
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
def put(ws, row, col, val, font=F_CALC, fmt=None, fill=None):
    c = ws.cell(row, col, val); c.font = font; c.border = BOX
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    return c
def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v

wb = Workbook()
# ======================= INDICE =======================
ix = wb.active; ix.title = 'Index'
title(ix, 'Stock Market Game 2026 - Portfolio analysis', f'Group: {GROUP}  |  Corporate Finance & Financial Institutions 2')
head(ix, 4, 1, ['Sheet', 'Content', 'Instructions section'])
SHEETS = [('Portfolio', 'Initial portfolio: shares, average cost, weights, allocation by sector and style', 'B / 5.C'),
          ('Selection', 'Selection parameters of the holdings (P/E, P/B, PEG, ABR, revisions, Zacks Rank, score)', '5.C.b'),
          ('Watchlist', 'Monitoring list: 25 stocks that fit the strategy, with parameters', '5.D'),
          ('Orders', 'Orders of the initial portfolio (24/11 and 30/11) with fill prices and slippage', '4'),
          ('Trade_Log', 'Log of all orders (initial purchases and trades) with rationale', '6.2.1'),
          ('Prices', 'Daily closing prices adjusted for dividends (30/06-31/10/2026) and S&P 500', '6.1'),
          ('Returns', 'Daily returns of stocks, market and portfolio', '6.1.1 a-b'),
          ('Statistics', 'Arithmetic and geometric mean, holding-period return, variance and standard deviation', '6.1.1c, 6.1.2, 6.1.7'),
          ('Sectors', 'Sector sub-portfolios: daily returns and statistics', '6.1.3'),
          ('Styles', 'Style sub-portfolios (value, growth, momentum)', '6.1.4'),
          ('Base100', 'Cumulative indices (base 100) for stocks, sectors, styles, portfolio and market', '6.1.5'),
          ('Charts', 'Price movements of stocks, sectors, styles and portfolio vs S&P 500', '6.1.5'),
          ('Events', 'Abnormal returns: best and worst days, excess return over the market', '6.1.6'),
          ('Cov_Beta', 'Variance-covariance matrix, stock betas, portfolio beta, beta-return chart', '6.1.8, 6.1.9'),
          ('Correlation', 'Correlation matrix of stocks and market', '6.1.10'),
          ('Sharpe', 'Monthly returns, annualisation and Sharpe ratio of portfolio and market', '6.1.11, 6.1.12'),
          ('T_Prices', '6.2 Closing prices (unadjusted) in the trading period 23/11-23/12', '6.2.2'),
          ('T_Cash_Flows', '6.2 Dividends received and rounding adjustment (cash)', '6.2.2'),
          ('T_Holdings', '6.2 Daily composition: shares held and cash, computed from the trade log', '6.2.2 i'),
          ('T_Value', '6.2 End-of-day value, daily returns, comparison with S&P 500', '6.2.2 ii-iii'),
          ('T_Sharpe', '6.2 Standard deviation, Sharpe ratio of the period and comparison with 6.1.11', '6.2.2 iv-v'),
          ('T_Trade', '6.2 Effect of each trade up to 18/12', '6.2.1'),
          ('Checks', 'Automatic consistency checks (TRUE = ok)', '-')]
for i, (s, d, sec) in enumerate(SHEETS):
    c = put(ix, 5 + i, 1, s); c.hyperlink = f"#'{s}'!A1"; c.font = Font(name='Aptos', color='3D6A8E', underline='single')
    put(ix, 5 + i, 2, d); put(ix, 5 + i, 3, sec)
r = 6 + len(SHEETS); ix.cell(r, 1, 'Colour legend').font = Font(name='Aptos', bold=True)
for k, (txt, f) in enumerate([('Value entered (input / downloaded data)', F_IN), ('Calculation formula', F_CALC), ('Link to another sheet', F_LINK)]):
    ix.cell(r + 1 + k, 1, 'Example 123').font = Font(name='Aptos', color=f.color.rgb); ix.cell(r + 1 + k, 2, txt)
ix.cell(r + 5, 1, 'Data: Yahoo Finance. Section 6.1: closes adjusted for dividends and splits (Adj Close), same for stocks and S&P 500 (^GSPC). Section 6.2: unadjusted closes, dividends as cash. Risk-free: 12-month T-bill, 4% a year.').font = Font(name='Aptos', italic=True)
widths(ix, {'A': 16, 'B': 95, 'C': 22})

# ======================= PORTAFOGLIO =======================
pf = wb.create_sheet('Portfolio')
title(pf, 'Initial portfolio', 'Initial capital $1,000,000 - purchases on 24/11 and 30/11/2026; price = average cost')
head(pf, 4, 1, ['Ticker', 'Company', 'Sector', 'Industry', 'Style', 'Zacks Rank', 'N. shares', 'Average cost', 'Value', 'Weight', 'Target weight'])
P0, P1 = 5, 5 + n - 1
for i, rw in port.iterrows():
    r = P0 + i
    for j, v in enumerate([rw.ticker, rw.nome, rw.settore, rw.industria, rw.stile]): put(pf, r, 1 + j, v, F_IN)
    put(pf, r, 6, None if pd.isna(rw.zacks_rank) else int(rw.zacks_rank), F_IN).alignment = Alignment(horizontal='center')
    put(pf, r, 7, int(rw.azioni), F_IN, '#,##0'); put(pf, r, 8, float(rw.prezzo_acquisto), F_IN, USD)
    put(pf, r, 9, f'=G{r}*H{r}', fmt=USD); put(pf, r, 10, f'=I{r}/$I${P1+1}', fmt=PCT); put(pf, r, 11, float(rw.peso_target), F_IN, PCT)
tr = P1 + 1
put(pf, tr, 1, 'Total invested', fill=FILL_SUB).font = Font(name='Aptos', bold=True)
put(pf, tr, 9, f'=SUM(I{P0}:I{P1})', fmt=USD, fill=FILL_SUB); put(pf, tr, 10, f'=SUM(J{P0}:J{P1})', fmt=PCT, fill=FILL_SUB)
put(pf, tr + 2, 8, 'Initial capital'); put(pf, tr + 2, 9, 1_000_000, F_IN, USD)
put(pf, tr + 3, 8, 'Remaining cash'); put(pf, tr + 3, 9, f'=I{tr+2}-I{tr}', fmt=USD)
put(pf, tr + 4, 8, '% of capital invested'); put(pf, tr + 4, 9, f'=I{tr}/I{tr+2}', fmt=PCT, fill=FILL_KEY)
put(pf, tr + 5, 8, 'N. companies'); put(pf, tr + 5, 9, f'=COUNTA(A{P0}:A{P1})')
wb.defined_names['Weights'] = DefinedName('Weights', attr_text=f'Portfolio!$J${P0}:$J${P1}')
# allocazione per settore e stile
sr = tr + 8; head(pf, sr, 2, ['Sector', 'N. stocks', 'Weight'])
for k, s in enumerate(SECTORS):
    put(pf, sr + 1 + k, 2, s); put(pf, sr + 1 + k, 3, f'=COUNTIF($C${P0}:$C${P1},B{sr+1+k})')
    put(pf, sr + 1 + k, 4, f'=SUMIF($C${P0}:$C${P1},B{sr+1+k},$J${P0}:$J${P1})', fmt=PCT)
yr = sr + len(SECTORS) + 3; head(pf, yr, 2, ['Style', 'N. stocks', 'Weight'])
for k, s in enumerate(STYLES):
    put(pf, yr + 1 + k, 2, s); put(pf, yr + 1 + k, 3, f'=COUNTIF($E${P0}:$E${P1},B{yr+1+k})')
    put(pf, yr + 1 + k, 4, f'=SUMIF($E${P0}:$E${P1},B{yr+1+k},$J${P0}:$J${P1})', fmt=PCT)
for (r0, rows, ttl, anchor) in [(sr, len(SECTORS), 'Allocation by sector', 'M4'), (yr, 3, 'Allocation by style', 'M22')]:
    pc = PieChart(); pc.title = ttl
    pc.add_data(Reference(pf, min_col=4, min_row=r0, max_row=r0 + rows), titles_from_data=True)
    pc.set_categories(Reference(pf, min_col=2, min_row=r0 + 1, max_row=r0 + rows)); pc.width, pc.height = 14, 8.5
    from openpyxl.chart.label import DataLabelList
    pc.dataLabels = DataLabelList(); pc.dataLabels.showPercent = True; pf.add_chart(pc, anchor)
widths(pf, {'A': 10, 'B': 32, 'C': 24, 'D': 30, 'E': 11, 'F': 8, 'G': 10, 'H': 13, 'I': 15, 'J': 10, 'K': 10})
pf.freeze_panes = 'B5'

# ======================= PREZZI =======================
pr = wb.create_sheet('Prices'); cols = tk + ['SPX']
title(pr, 'Daily closing prices adjusted for dividends (Adjusted Close)', 'Source: Yahoo Finance, closing prices ADJUSTED for dividends and splits (Adj Close). 30/06/2026 = base price for the 1 July return')
head(pr, 3, 1, ['Date'] + cols); R0 = 4; RN = R0 + T0 - 1
for i, (d, row) in enumerate(prices.iterrows()):
    put(pr, R0 + i, 1, d.to_pydatetime(), F_IN, DATE)
    for j, c in enumerate(cols): put(pr, R0 + i, 2 + j, round(float(row[c]), 4), F_IN, '#,##0.00')
pr.freeze_panes = 'B4'; widths(pr, {'A': 12})

# ======================= RENDIMENTI =======================
re = wb.create_sheet('Returns'); SPXc = n + 2; PFc = n + 3
title(re, 'Daily returns  r(t) = (P(t) - P(t-1)) / P(t-1)', 'Portfolio: R(p,t) = Σ w(i) · r(i,t) with the initial portfolio weights (no trades)')
put(re, 3, 1, 'Ticker', F_HEAD, fill=FILL_HEAD); put(re, 4, 1, 'Weight', fill=FILL_SUB); put(re, 5, 1, 'Sector', fill=FILL_SUB); put(re, 6, 1, 'Style', fill=FILL_SUB)
for j in range(n):
    c = 2 + j; pfr = P0 + j
    put(re, 3, c, f'=Prices!{L(c)}3', F_HEAD, fill=FILL_HEAD)
    put(re, 4, c, f'=Portfolio!J{pfr}', F_LINK, PCT); put(re, 5, c, f'=Portfolio!C{pfr}', F_LINK); put(re, 6, c, f'=Portfolio!E{pfr}', F_LINK)
put(re, 3, SPXc, 'SPX', F_HEAD, fill=FILL_HEAD); put(re, 3, PFc, 'Portfolio', F_HEAD, fill=FILL_HEAD)
put(re, 7, 1, 'Date', F_HEAD, fill=FILL_HEAD)
D0 = 8; DN = D0 + T - 1; S, E = L(2), L(n + 1)
for t in range(T):
    r = D0 + t; p = R0 + 1 + t
    put(re, r, 1, f'=Prices!A{p}', F_LINK, DATE)
    for j in range(n + 1):
        c = L(2 + j); put(re, r, 2 + j, f'=(Prices!{c}{p}-Prices!{c}{p-1})/Prices!{c}{p-1}', fmt=PCT)
    put(re, r, PFc, f'=SUMPRODUCT(${S}$4:${E}$4,{S}{r}:{E}{r})', fmt=PCT, fill=FILL_KEY)
re.freeze_panes = 'B8'; widths(re, {'A': 12})
def RR(col): return f'Returns!${L(col)}${D0}:${L(col)}${DN}'

# ======================= STATISTICHE =======================
st = wb.create_sheet('Statistics')
title(st, 'Descriptive statistics of daily returns (01/07-31/10/2026)', 'Geometric = [Π(1+r)]^(1/T) - 1   |   HPR = Π(1+r) - 1   |   Sample variance and st. dev. (VAR.S, STDEV.S)')
head(st, 4, 1, ['Stock', 'Sector', 'Style', 'N. observations', 'Arithmetic mean', 'Geometric mean', 'Holding-period return', 'Variance', 'Daily st. dev.', 'Annual st. dev. (√250)', 'Risk rank (1 = riskiest)'])
names = tk + ['Portfolio', 'SPX']; colmap = {**{t: 2 + j for j, t in enumerate(tk)}, 'Portfolio': PFc, 'SPX': SPXc}
ST0 = 5
for i, nm in enumerate(names):
    r = ST0 + i; rg = RR(colmap[nm]); stock = i < n
    put(st, r, 1, nm, F_CALC if not stock else F_LINK, fill=None if stock else FILL_SUB).font = Font(name='Aptos', bold=not stock, color='0F1B2A' if not stock else '3C7A5A')
    if stock: put(st, r, 1, f'=Portfolio!A{P0+i}', F_LINK); put(st, r, 2, f'=Portfolio!C{P0+i}', F_LINK); put(st, r, 3, f'=Portfolio!E{P0+i}', F_LINK)
    else:
        for cc in (2, 3): put(st, r, cc, '-', fill=FILL_SUB)
    put(st, r, 4, f'=COUNT({rg})'); put(st, r, 5, f'=AVERAGE({rg})', fmt=PCT4)
    st.cell(r, 7).value = ArrayFormula(f'G{r}', f'=PRODUCT(1+{rg})-1'); st.cell(r, 7).number_format = PCT; st.cell(r, 7).border = BOX
    put(st, r, 6, f'=(1+G{r})^(1/D{r})-1', fmt=PCT4); put(st, r, 8, f'=VAR.S({rg})', fmt='0.000000')
    put(st, r, 9, f'=SQRT(H{r})', fmt=PCT); put(st, r, 10, f'=I{r}*SQRT(250)', fmt=PCT)
    if stock: put(st, r, 11, f'=RANK(I{r},$I${ST0}:$I${ST0+n-1},0)')
STN = ST0 + n - 1
st.conditional_formatting.add(f'J{ST0}:J{STN}', DataBarRule(start_type='min', end_type='max', color='F4B183'))
st.conditional_formatting.add(f'G{ST0}:G{STN}', ColorScaleRule(start_type='min', start_color='F8696B', mid_type='num', mid_value=0, mid_color='FFFFFF', end_type='max', end_color='63BE7B'))
k = STN + 5; put(st, k, 1, 'Riskiest stock'); put(st, k, 2, f'=INDEX($A${ST0}:$A${STN},MATCH(MAX($I${ST0}:$I${STN}),$I${ST0}:$I${STN},0))', fill=FILL_KEY)
put(st, k + 1, 1, 'Least risky stock'); put(st, k + 1, 2, f'=INDEX($A${ST0}:$A${STN},MATCH(MIN($I${ST0}:$I${STN}),$I${ST0}:$I${STN},0))', fill=FILL_KEY)
put(st, k + 2, 1, 'Best HPR'); put(st, k + 2, 2, f'=INDEX($A${ST0}:$A${STN},MATCH(MAX($G${ST0}:$G${STN}),$G${ST0}:$G${STN},0))', fill=FILL_KEY)
put(st, k + 3, 1, 'Worst HPR'); put(st, k + 3, 2, f'=INDEX($A${ST0}:$A${STN},MATCH(MIN($G${ST0}:$G${STN}),$G${ST0}:$G${STN},0))', fill=FILL_KEY)
bc = BarChart(); bc.type = 'bar'; bc.title = 'Holding-period return by stock'; bc.height, bc.width = 11, 16
bc.add_data(Reference(st, min_col=7, min_row=4, max_row=STN + 2), titles_from_data=True); bc.set_categories(Reference(st, min_col=1, min_row=5, max_row=STN + 2)); bc.legend = None
st.add_chart(bc, 'M4')
widths(st, {'A': 13, 'B': 22, 'C': 11, 'D': 10, 'E': 12, 'F': 12, 'G': 13, 'H': 11, 'I': 12, 'J': 12, 'K': 13}); st.freeze_panes = 'B5'

# ======================= SETTORI / STILI =======================
def subport(name, groups, row_key, stitle):
    ws = wb.create_sheet(name)
    title(ws, stitle, 'Daily sub-portfolio return = Σ w(i)·r(i,t) / Σ w(i) over the stocks of the group (initial portfolio weights)')
    head(ws, 4, 1, ['Date'] + groups); G0 = 5
    kr = f'Returns!${S}${row_key}:${E}${row_key}'; wr = f'Returns!${S}$4:${E}$4'
    for t in range(T):
        r = G0 + t; put(ws, r, 1, f'=Returns!A{D0+t}', F_LINK, DATE)
        for j in range(len(groups)):
            c = L(2 + j); put(ws, r, 2 + j, f'=SUMPRODUCT(({kr}={c}$4)*{wr}*Returns!${S}{D0+t}:${E}{D0+t})/SUMIF({kr},{c}$4,{wr})', fmt=PCT)
    GN = G0 + T - 1; sc = len(groups) + 3
    head(ws, 4, sc, ['Group', 'N. stocks', 'Weight', 'Arithm. mean', 'Geom. mean', 'HPR', 'Daily st. dev.', 'Annual st. dev.'])
    for j, g in enumerate(groups):
        r = 5 + j; c = L(2 + j); rg = f'{c}${G0}:{c}${GN}'; x = lambda k: L(sc + k)
        put(ws, r, sc, g); put(ws, r, sc + 1, f'=COUNTIF({kr},{x(0)}{r})'); put(ws, r, sc + 2, f'=SUMIF({kr},{x(0)}{r},{wr})', fmt=PCT)
        put(ws, r, sc + 3, f'=AVERAGE({rg})', fmt=PCT4); ws.cell(r, sc + 5).value = ArrayFormula(f'{x(5)}{r}', f'=PRODUCT(1+{rg})-1')
        ws.cell(r, sc + 5).number_format = PCT; ws.cell(r, sc + 5).border = BOX; ws.cell(r, sc + 5).fill = FILL_KEY
        put(ws, r, sc + 4, f'=(1+{x(5)}{r})^(1/COUNT({rg}))-1', fmt=PCT4); put(ws, r, sc + 6, f'=STDEV.S({rg})', fmt=PCT); put(ws, r, sc + 7, f'={x(6)}{r}*SQRT(250)', fmt=PCT)
    rr = 5 + len(groups); put(ws, rr, sc, 'Portfolio', fill=FILL_SUB); put(ws, rr, sc + 5, f"=Statistics!G{ST0+n}", F_LINK, PCT); put(ws, rr, sc + 6, f"=Statistics!I{ST0+n}", F_LINK, PCT)
    put(ws, rr + 1, sc, 'S&P 500', fill=FILL_SUB); put(ws, rr + 1, sc + 5, f"=Statistics!G{ST0+n+1}", F_LINK, PCT); put(ws, rr + 1, sc + 6, f"=Statistics!I{ST0+n+1}", F_LINK, PCT)
    bc = BarChart(); bc.title = f'HPR by {"sector" if name == "Sectors" else "style"} vs portfolio and market'; bc.height, bc.width = 8, 16; bc.legend = None
    bc.add_data(Reference(ws, min_col=sc + 5, min_row=4, max_row=rr + 1), titles_from_data=True); bc.set_categories(Reference(ws, min_col=sc, min_row=5, max_row=rr + 1))
    ws.add_chart(bc, f'{L(sc)}{rr + 4}')
    ws.freeze_panes = 'B5'; ws.column_dimensions['A'].width = 12; ws.column_dimensions[L(sc)].width = 24
    for j in range(len(groups)): ws.column_dimensions[L(2 + j)].width = 13
    return G0, GN
SE0, SEN = subport('Sectors', SECTORS, 5, 'Returns by sector')
SY0, SYN = subport('Styles', STYLES, 6, 'Returns by investment style')

# ======================= BASE 100 =======================
bz = wb.create_sheet('Base100')
title(bz, 'Cumulative indices, base 100:  I(t) = I(t-1) · (1 + r(t)),  I(30/06) = 100')
series = [(t, 'Returns', 2 + j) for j, t in enumerate(tk)] + [('Portfolio', 'Returns', PFc), ('SPX', 'Returns', SPXc)] \
         + [(s, 'Sectors', 2 + j) for j, s in enumerate(SECTORS)] + [(s, 'Styles', 2 + j) for j, s in enumerate(STYLES)]
head(bz, 3, 1, ['Date'] + [s[0] for s in series]); B0 = 4
put(bz, B0, 1, f'=Prices!A{R0}', F_LINK, DATE)
for j, (nm, sh, col) in enumerate(series):
    put(bz, B0, 2 + j, 100, F_IN, '0.00')
    off = (D0 if sh == 'Returns' else 5)
    for t in range(T):
        r = B0 + 1 + t; put(bz, r, 2 + j, f'={L(2+j)}{r-1}*(1+{sh}!{L(col)}{off+t})', fmt='0.00')
for t in range(T): put(bz, B0 + 1 + t, 1, f'=Returns!A{D0+t}', F_LINK, DATE)
BN = B0 + T; bz.freeze_panes = 'B4'; bz.column_dimensions['A'].width = 12

# ======================= GRAFICI =======================
gr = wb.create_sheet('Charts'); title(gr, 'Price movements (base 100 = 30/06/2026)')
def line(ttl, cols_idx, anchor, w=24, h=10):
    ch = LineChart(); ch.title = ttl; ch.y_axis.title = 'Index (base 100)'; ch.width, ch.height = w, h
    ch.x_axis.number_format = 'dd/mm'; ch.x_axis.majorTimeUnit = 'months'
    for ci in cols_idx:
        s = Series(Reference(bz, min_col=ci, min_row=B0, max_row=BN), title_from_data=False, title=None)
        s.tx = None; ch.series.append(s)
        from openpyxl.chart.series import SeriesLabel; from openpyxl.chart.data_source import StrRef
        s.tx = SeriesLabel(strRef=StrRef(f"'Base100'!${L(ci)}$3")); s.smooth = False; s.graphicalProperties.line.width = 15000
        s.graphicalProperties.line.solidFill = PALETTE[len(ch.series) - 1 if False else (len(ch.series) - 1) % len(PALETTE)]
    ch.set_categories(Reference(bz, min_col=1, min_row=B0, max_row=BN)); ch.legend.position = 'b'
    lo, hi = YR(cols_idx); ch.y_axis.scaling.min, ch.y_axis.scaling.max = lo, hi; gr.add_chart(ch, anchor)
import math
_r = prices.pct_change().dropna(); _w = (port.azioni*port.prezzo_acquisto); _w = pd.Series((_w/_w.sum()).values, index=tk)
_ser = {t: _r[t] for t in tk + ['SPX']}; _ser['Portfolio'] = _r[tk] @ _w
for col_, groups_ in (('settore', SECTORS), ('stile', STYLES)):
    for g in groups_:
        m_ = list(port.ticker[port[col_] == g]); _ser[g] = _r[m_] @ (_w[m_]/_w[m_].sum())
def YR(cols_idx):  # min/max dell'asse Y calcolati dai dati (solo per la scala del grafico)
    vals = [v for ci in cols_idx for v in 100*(1+_ser[series[ci-2][0]]).cumprod()] + [100]
    return math.floor(min(vals)/5)*5, math.ceil(max(vals)/5)*5
idx = {nm: 2 + j for j, (nm, _, _) in enumerate(series)}
line('Portfolio vs S&P 500', [idx['Portfolio'], idx['SPX']], 'A3')
line('Sector sub-portfolios vs S&P 500', [2 + n + 2 + k for k in range(len(SECTORS))] + [idx['SPX']], 'A25')
line('Style sub-portfolios vs S&P 500', [2 + n + 2 + len(SECTORS) + k for k in range(3)] + [idx['SPX']], 'A47')
for k, s in enumerate(STYLES):
    line(f'Stocks {s}', [2 + j for j, t in enumerate(tk) if port.stile[j] == s], f'A{69 + 22*k}')

# ======================= EVENTI =======================
ev = wb.create_sheet('Events')
title(ev, 'Abnormal returns (6.1.6)', 'Excess return = r(i,t) - r(SPX,t). Days beyond ±2 standard deviations of the stock are counted; causes from news searches')
head(ev, 4, 1, ['Stock', 'Best day', 'Date', 'Worst day', 'Date', 'Max excess return vs SPX', 'Date', 'N. days beyond ±2σ', 'Cause / news (from research)'])
spx = RR(SPXc)
for j, t in enumerate(tk + ['SPX']):
    r = 5 + j; col = 2 + j if j < n else SPXc; rg = RR(col); dates = f'Returns!$A${D0}:$A${DN}'
    put(ev, r, 1, f'=Returns!{L(col)}3', F_LINK)
    put(ev, r, 2, f'=MAX({rg})', fmt=PCT); put(ev, r, 3, f'=INDEX({dates},MATCH(B{r},{rg},0))', fmt=DATE)
    put(ev, r, 4, f'=MIN({rg})', fmt=PCT); put(ev, r, 5, f'=INDEX({dates},MATCH(D{r},{rg},0))', fmt=DATE)
    if j < n:
        ev.cell(r, 6).value = ArrayFormula(f'F{r}', f'=MAX({rg}-{spx})'); ev.cell(r, 6).number_format = PCT; ev.cell(r, 6).border = BOX
        ev.cell(r, 7).value = ArrayFormula(f'G{r}', f'=INDEX({dates},MATCH(F{r},{rg}-{spx},0))'); ev.cell(r, 7).number_format = DATE; ev.cell(r, 7).border = BOX
        ev.cell(r, 8).value = ArrayFormula(f'H{r}', f'=SUM(--(ABS({rg}-AVERAGE({rg}))>2*STDEV.S({rg})))'); ev.cell(r, 8).border = BOX
    NEWS = {'MSFT': '30/07: Microsoft Q4 results, Azure +43%; largest daily gain in 18 years',
            'MU': '30/07: chip rally after Microsoft results; 01/07: chip sell-off on overproduction fears',
            'PWR': '30/07: AI infrastructure rally after Microsoft results; 22/10: AI sell-off',
            'DHR': '21/07: beat on EPS but cut 2026 core revenue growth to 3-4% (respiratory testing, bioprocessing)',
            'TMUS': '09/10: SpaceX buys 800 MHz spectrum for Starlink; worst day as a public company',
            'VLO': '27/10: refiners fall as oil drops on Middle East diplomacy hopes; no company news',
            'REGN': '30/10: Q3 revenue $5.12bn vs $4.60bn expected, driven by Dupixent'}
    put(ev, r, 9, NEWS.get(tk[j] if j < n else '', ''), F_IN)
widths(ev, {'A': 10, 'B': 12, 'C': 12, 'D': 12, 'E': 12, 'F': 14, 'G': 12, 'H': 11, 'I': 70})

# ======================= COV / BETA =======================
cv = wb.create_sheet('Cov_Beta'); allc = [2 + j for j in range(n)] + [SPXc]; m = len(allc)
title(cv, 'Variance-covariance matrix of daily returns (COVARIANCE.S) and Beta', 'Beta(i) = Cov(r(i), R(m)) / Var(R(m)), market = S&P 500')
head(cv, 4, 1, [''] + tk + ['SPX'])
for a in range(m):
    put(cv, 5 + a, 1, f'=Returns!{L(allc[a])}3', F_HEAD, fill=FILL_HEAD)
    for b in range(m):
        f = f'=VAR.S({RR(allc[a])})' if a == b else f'=COVARIANCE.S({RR(allc[a])},{RR(allc[b])})'
        put(cv, 5 + a, 2 + b, f, fmt='0.000000', fill=FILL_SUB if a == b else None)
CN = 5 + m - 1; mc = L(1 + m)
cv.conditional_formatting.add(f'B5:{mc}{CN}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='F4B183'))
b0 = CN + 3; head(cv, b0, 1, ['Stock', 'Cov(i, SPX)', 'Var(SPX)', 'Beta', 'Weight', 'Weight × Beta', 'Arithm. daily mean', 'Interpretation'])
for j in range(n):
    r = b0 + 1 + j
    put(cv, r, 1, f'=A{5+j}', F_CALC); put(cv, r, 2, f'={mc}{5+j}', fmt='0.000000'); put(cv, r, 3, f'=${mc}${CN}', fmt='0.000000')
    put(cv, r, 4, f'=B{r}/C{r}', fmt='0.00', fill=FILL_KEY); put(cv, r, 5, f'=Portfolio!J{P0+j}', F_LINK, PCT); put(cv, r, 6, f'=D{r}*E{r}', fmt='0.0000')
    put(cv, r, 7, f'=Statistics!E{ST0+j}', F_LINK, PCT4); put(cv, r, 8, f'=IF(D{r}>1,"Riskier than the market (aggressive)",IF(D{r}<1,"Less risky than the market (defensive)","Same as the market"))')
BE = b0 + n; rb = BE + 1
put(cv, rb, 1, 'SPX', fill=FILL_SUB); put(cv, rb, 4, f'={mc}{CN}/{mc}{CN}', fmt='0.00', fill=FILL_SUB)
put(cv, rb + 2, 1, 'PORTFOLIO BETA  β(p) = Σ w(i)·β(i)').font = Font(name='Aptos', bold=True); put(cv, rb + 2, 4, f'=SUMPRODUCT(E{b0+1}:E{BE},D{b0+1}:D{BE})', fmt='0.00', fill=FILL_KEY)
wb.defined_names['BetaPortfolio'] = DefinedName('BetaPortfolio', attr_text=f'Cov_Beta!$D${rb+2}')
put(cv, rb + 3, 1, 'Average daily return, portfolio'); put(cv, rb + 3, 4, f'=Statistics!E{ST0+n}', F_LINK, PCT4)
put(cv, rb + 4, 1, 'Average daily return, S&P 500'); put(cv, rb + 4, 4, f'=Statistics!E{ST0+n+1}', F_LINK, PCT4)
put(cv, rb + 5, 1, 'Correlation beta - average return (stocks)'); put(cv, rb + 5, 4, f'=CORREL(D{b0+1}:D{BE},G{b0+1}:G{BE})', fmt='0.00')
sc_ = ScatterChart(); sc_.title = 'Beta vs average daily return'; sc_.style = 13; sc_.x_axis.title = 'Beta'; sc_.y_axis.title = 'Average daily return'
s = Series(Reference(cv, min_col=7, min_row=b0 + 1, max_row=BE), Reference(cv, min_col=4, min_row=b0 + 1, max_row=BE), title='Stocks')
s.marker.symbol = 'circle'; s.marker.size = 8; s.graphicalProperties.line.noFill = True; s.trendline = Trendline(trendlineType='linear', dispRSqr=True)
sc_.series.append(s); sc_.y_axis.number_format = '0.00%'; sc_.width, sc_.height = 18, 11; cv.add_chart(sc_, f'J{b0}')
cv.column_dimensions['A'].width = 14; cv.freeze_panes = 'B5'
for j in range(2, m + 2): cv.column_dimensions[L(j)].width = 11

# ======================= CORRELAZIONE =======================
co = wb.create_sheet('Correlation'); title(co, 'Correlation matrix of daily returns (CORREL)')
head(co, 4, 1, [''] + tk + ['SPX'])
for a in range(m):
    put(co, 5 + a, 1, f'=Returns!{L(allc[a])}3', F_HEAD, fill=FILL_HEAD)
    for b in range(m): put(co, 5 + a, 2 + b, f'=CORREL({RR(allc[a])},{RR(allc[b])})', fmt='0.00')
co.conditional_formatting.add(f'B5:{mc}{CN}', ColorScaleRule(start_type='num', start_value=-1, start_color='5B9BD5', mid_type='num', mid_value=0, mid_color='FFFFFF', end_type='num', end_value=1, end_color='F8696B'))
k = CN + 3; sn = L(n + 1)
put(co, k, 1, 'Average correlation between pairs of stocks'); put(co, k, 5, f'=(SUM(B5:{sn}{4+n})-{n})/({n}*({n}-1))', fmt='0.00', fill=FILL_KEY)
put(co, k + 1, 1, 'Highest correlation between two stocks'); co.cell(k + 1, 5).value = ArrayFormula(f'E{k+1}', f'=MAX(IF(B5:{sn}{4+n}<0.9999,B5:{sn}{4+n}))'); co.cell(k + 1, 5).number_format = '0.00'
put(co, k + 2, 1, 'Lowest correlation between two stocks'); put(co, k + 2, 5, f'=MIN(B5:{sn}{4+n})', fmt='0.00')
put(co, k + 3, 1, 'Average correlation stocks - S&P 500'); put(co, k + 3, 5, f'=AVERAGE({mc}5:{mc}{4+n})', fmt='0.00')
co.column_dimensions['A'].width = 14; co.freeze_panes = 'B5'
for j in range(2, m + 2): co.column_dimensions[L(j)].width = 7

# ======================= SHARPE =======================
sh = wb.create_sheet('Sharpe')
title(sh, 'Risk-adjusted return: Sharpe ratio = (R(p, annual) - Rf) / σ(p, annual)', 'Annual R = (1 + arithmetic average monthly return)^12 - 1   |   annual σ = daily σ · √250   |   month-end prices')
head(sh, 4, 1, ['Month end'] + cols); M0 = 5
for k in range(5):
    r = M0 + k; put(sh, r, 1, f'=EOMONTH(DATE(2026,6,1),{k})', fmt=DATE)
    for j in range(n + 1):
        c = L(2 + j); put(sh, r, 2 + j, f'=INDEX(Prices!{c}${R0}:{c}${RN},MATCH($A{r},Prices!$A${R0}:$A${RN},1))', F_LINK, '#,##0.00')
r1 = M0 + 6; head(sh, r1, 1, ['Monthly return'] + cols + ['Portfolio'])
for k in range(4):
    r = r1 + 1 + k; put(sh, r, 1, f'=TEXT(A{M0+1+k},"mmm yyyy")')
    for j in range(n + 1):
        c = L(2 + j); put(sh, r, 2 + j, f'=({c}{M0+1+k}-{c}{M0+k})/{c}{M0+k}', fmt=PCT)
    put(sh, r, n + 3, f'=SUMPRODUCT(Portfolio!$J${P0}:$J${P1},TRANSPOSE(B{r}:{L(n+1)}{r}))', fmt=PCT, fill=FILL_KEY)
    sh.cell(r, n + 3).value = ArrayFormula(f'{L(n+3)}{r}', f'=SUMPRODUCT(Portfolio!$J${P0}:$J${P1},TRANSPOSE(B{r}:{L(n+1)}{r}))')
r2 = r1 + 7; head(sh, r2, 1, ['Indicator', 'Portfolio', 'S&P 500'])
pc, mk = L(n + 3), L(n + 2); MR = f'{r1+1}:{{c}}{r1+4}'
rows_ = [('Average monthly return (arithm.)', f'=AVERAGE({pc}{r1+1}:{pc}{r1+4})', f'=AVERAGE({mk}{r1+1}:{mk}{r1+4})', PCT),
         ('Annual return  (1+Rm)^12 - 1', f'=(1+B{r2+1})^12-1', f'=(1+C{r2+1})^12-1', PCT),
         ('Daily st. dev.', f'=Statistics!I{ST0+n}', f'=Statistics!I{ST0+n+1}', PCT),
         ('Annual st. dev.  σ·√250', f'=B{r2+3}*SQRT(250)', f'=C{r2+3}*SQRT(250)', PCT),
         ('Risk-free (12-month T-bill)', 0.04, f'=B{r2+5}', PCT),
         ('SHARPE RATIO', f'=(B{r2+2}-B{r2+5})/B{r2+4}', f'=(C{r2+2}-C{r2+5})/C{r2+4}', '0.00'),
         ('Beta', '=BetaPortfolio', 1, '0.00')]
for i, (lab, a, b, fm) in enumerate(rows_):
    r = r2 + 1 + i; key = lab == 'SHARPE RATIO'
    put(sh, r, 1, lab, fill=FILL_KEY if key else None).font = Font(name='Aptos', bold=key)
    put(sh, r, 2, a, F_IN if isinstance(a, float) else (F_LINK if 'Statistics' in str(a) or 'Beta' in str(a) else F_CALC), fm, FILL_KEY if key else None)
    put(sh, r, 3, b, F_LINK if 'Statistics' in str(b) else F_CALC, fm, FILL_KEY if key else None)
wb.defined_names['Rf'] = DefinedName('Rf', attr_text=f'Sharpe!$B${r2+5}')
wb.defined_names['Sharpe61'] = DefinedName('Sharpe61', attr_text=f'Sharpe!$B${r2+6}')
wb.defined_names['Sharpe61_SPX'] = DefinedName('Sharpe61_SPX', attr_text=f'Sharpe!$C${r2+6}')
put(sh, r2 + 9, 1, 'Result'); put(sh, r2 + 9, 2, f'=IF(B{r2+6}>C{r2+6},"The portfolio beat the market on a risk-adjusted basis","The market had a higher risk-adjusted return than the portfolio")')
bc = BarChart(); bc.title = 'Sharpe ratio: portfolio vs S&P 500'; bc.height, bc.width = 7, 12; bc.legend = None
bc.add_data(Reference(sh, min_col=2, max_col=3, min_row=r2 + 6), from_rows=True, titles_from_data=False)
bc.set_categories(Reference(sh, min_col=2, max_col=3, min_row=r2)); sh.add_chart(bc, f'E{r2}')
widths(sh, {'A': 34, 'B': 14, 'C': 14}); sh.freeze_panes = 'B5'


# ======================= SELEZIONE / WATCHLIST =======================
SEL_COLS = [('ticker', 'Ticker', None), ('nome', 'Company', None), ('settore', 'Sector', None), ('stile', 'Style', None),
            ('zacks_rank', 'Zacks Rank', '0'), ('zacks_vgm', 'Zacks VGM Score', None), ('score', 'Revision score (Zacks proxy)', '0.00'), ('PE', 'P/E (ttm)', '0.0'),
            ('PE_fwd', 'Forward P/E', '0.0'), ('PB', 'P/B', '0.0'), ('PEG', 'PEG', '0.00'), ('ABR', 'ABR (1=Strong Buy)', '0.00'),
            ('n_analisti', 'N. analysts', '0'), ('rev_su_30g', 'Revisions ↑ 30d', '0'), ('rev_giu_30g', 'Revisions ↓ 30d', '0'),
            ('var_stima_60g_%', 'EPS estimate change 60d %', '0.0'), ('upside_target_%', 'Upside to price target %', '0.0'),
            ('surprise_4q_%', 'Avg EPS surprise 4Q %', '0.0'), ('mom_3m_%', 'Momentum 3m %', '0.0'), ('mom_6m_%', 'Momentum 6m %', '0.0'),
            ('beta', 'Beta (5 years)', '0.00'), ('mkt_cap_mld', 'Market cap $bn', '#,##0')]
def seltab(name, df, ttl, sub):
    ws = wb.create_sheet(name); title(ws, ttl, sub); head(ws, 4, 1, [c[1] for c in SEL_COLS] + ['Agreement'])
    for i, (_, rw) in enumerate(df.iterrows()):
        r = 5 + i
        for j, (k, _, fm) in enumerate(SEL_COLS):
            v = rw.get(k); v = None if (isinstance(v, float) and pd.isna(v)) else v
            put(ws, r, 1 + j, v, F_IN, fm)
        ci = {k: L(1 + j) for j, (k, _, _) in enumerate(SEL_COLS)}; put(ws, r, len(SEL_COLS) + 1, f"=IFERROR(({ci['rev_su_30g']}{r}-{ci['rev_giu_30g']}{r})/({ci['rev_su_30g']}{r}+{ci['rev_giu_30g']}{r}),0)", fmt='0.00')
    e = 4 + len(df); put(ws, e + 1, 1, 'Average', fill=FILL_SUB)
    for j in range(5, len(SEL_COLS) + 2):
        if j in (2, 3, 4, 6): continue
        put(ws, e + 1, j, f'=IFERROR(AVERAGE({L(j)}5:{L(j)}{e}),"")', fmt=SEL_COLS[j-1][2] if j <= len(SEL_COLS) else '0.00', fill=FILL_SUB)
    ws.conditional_formatting.add(f'G5:G{e}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='63BE7B'))
    ws.conditional_formatting.add(f'L5:L{e}', ColorScaleRule(start_type='min', start_color='63BE7B', end_type='max', end_color='FFFFFF'))
    ws.conditional_formatting.add(f'E5:E{e}', ColorScaleRule(start_type='num', start_value=1, start_color='63BE7B', mid_type='num', mid_value=3, mid_color='FFEB84', end_type='num', end_value=5, end_color='F8696B'))
    n0 = e + 3
    for k, txt in enumerate(['Sources: Yahoo Finance (multiples, ABR, EPS revisions and trend, surprises) on 23/11/2026; Zacks Rank and VGM Score from zacks.com on 27/11/2026.',
                             'Score = 0.40·z(Agreement) + 0.25·z(Magnitude 60d) + 0.20·z(−ABR) + 0.15·z(Upside to target): rebuilds the Zacks criteria (Agreement, Magnitude, Upside, Surprise).',
                             'Agreement = (upward − downward revisions)/(total revisions), last 30 days, current fiscal year.']):
        ws.cell(n0 + k, 1, txt).font = Font(name='Aptos', italic=True, color='4A5868')
    widths(ws, {'A': 8, 'B': 30, 'C': 22, 'D': 10}); ws.freeze_panes = 'C5'
    for j in range(5, len(SEL_COLS) + 2): ws.column_dimensions[L(j)].width = 11
    ws.row_dimensions[4].height = 45
    return ws
seltab('Selection', port, 'Selection parameters - initial portfolio stocks', 'Green = better. ABR: 1 = Strong Buy, 5 = Strong Sell. Zacks Rank: 1 = Strong Buy')
seltab('Watchlist', pd.read_csv('dati/watchlist.csv'), 'Monitoring list (25 stocks)', 'Candidates for replacements and new purchases during the trading period')

# ======================= ORDINI =======================
od = wb.create_sheet('Orders')
ORD = pd.concat([pd.read_csv('dati/ordini_24nov.csv').assign(giorno='24/11'), pd.read_csv('dati/ordini_30nov.csv').assign(giorno='30/11')], ignore_index=True)
title(od, 'Initial portfolio orders - 24/11 and 30/11/2026', 'Market, Day Only, $0 commission. Preview price = estimate when the order was sent; fill price = actual execution (Trade History)')
head(od, 4, 1, ['N.', 'Ticker', 'Order no.', 'Day and time (ET)', 'Shares ordered', 'Preview price', 'Preview total (platform)', 'Recomputed total', 'Difference',
                'Status', 'Shares filled', 'Fill price', 'Actual cost', 'Slippage $', 'Slippage %'])
for i, rw in ORD.iterrows():
    r = 5 + i; put(od, r, 1, i + 1); put(od, r, 2, rw.ticker, F_IN); put(od, r, 3, None if pd.isna(rw.n_ordine) else str(int(rw.n_ordine)), F_IN)
    put(od, r, 4, rw.giorno + ('' if pd.isna(rw.ora_ET) else ' ' + rw.ora_ET), F_IN); put(od, r, 5, int(rw.azioni), F_IN, '#,##0'); put(od, r, 6, float(rw.prezzo_anteprima), F_IN, USD)
    put(od, r, 7, float(rw.totale_anteprima), F_IN, USD); put(od, r, 8, f'=E{r}*F{r}', fmt=USD); put(od, r, 9, f'=G{r}-H{r}', fmt=USD)
    put(od, r, 10, {'Eseguito': 'Filled', 'Pending': 'Pending'}.get(rw.stato, rw.stato), F_IN); put(od, r, 11, None if pd.isna(rw.azioni_eseguite) else int(rw.azioni_eseguite), F_IN, '#,##0')
    put(od, r, 12, None if pd.isna(rw.prezzo_fill) else float(rw.prezzo_fill), F_IN, USD)
    put(od, r, 13, f'=IF(L{r}="","",K{r}*L{r})', fmt=USD); put(od, r, 14, f'=IF(L{r}="","",M{r}-K{r}*F{r})', fmt=USD); put(od, r, 15, f'=IF(L{r}="","",L{r}/F{r}-1)', fmt=PCT)
e = 4 + len(ORD); put(od, e + 1, 2, 'Total', fill=FILL_SUB)
for c in (7, 8, 9, 13, 14): put(od, e + 1, c, f'=SUM({L(c)}5:{L(c)}{e})', fmt=USD, fill=FILL_SUB)
put(od, e + 3, 6, 'Initial capital'); put(od, e + 3, 8, 1_000_000, F_IN, USD)
put(od, e + 4, 6, 'Estimated cash (previews)'); put(od, e + 4, 8, f'=H{e+3}-H{e+1}', fmt=USD, fill=FILL_KEY)
put(od, e + 5, 6, '% invested (previews)'); put(od, e + 5, 8, f'=H{e+1}/H{e+3}', fmt=PCT, fill=FILL_KEY)
put(od, e + 6, 6, 'Actual cash (after fills)'); put(od, e + 6, 8, f'=IF(COUNT(L5:L{e})={len(ORD)},H{e+3}-M{e+1},"waiting for fills")', fmt=USD, fill=FILL_KEY)
widths(od, {'A': 4, 'B': 8, 'C': 12, 'D': 10, 'E': 9, 'F': 12, 'G': 15, 'H': 15, 'I': 10, 'J': 9, 'K': 9, 'L': 11, 'M': 14, 'N': 11, 'O': 9}); od.row_dimensions[4].height = 42
# ======================= REGISTRO OPERAZIONI =======================
rg = wb.create_sheet('Trade_Log'); title(rg, 'Trade log', 'All orders from the Investopedia Trade History; the 6.2 sheets compute holdings and cash from this log')
head(rg, 4, 1, ['Date', 'Ticker', 'Buy / Sell', 'N. shares', 'Fill price', 'Value', 'Commission', 'Type', 'Rationale'])
REG = pd.concat([pd.read_csv('dati/ordini_24nov.csv').assign(d=dt.datetime(2026, 11, 24), tipo='Initial portfolio (1st purchase)'),
                 pd.read_csv('dati/ordini_30nov.csv').assign(d=dt.datetime(2026, 11, 30), tipo='Initial portfolio (2nd purchase)')], ignore_index=True)
sty_map = dict(zip(port.ticker, port.stile)); sc_map = dict(zip(port.ticker, port.score))
for i, rw in REG.iterrows():
    r = 5 + i; q = rw.azioni_eseguite if not pd.isna(rw.azioni_eseguite) else rw.azioni; px_ = rw.prezzo_fill if not pd.isna(rw.prezzo_fill) else rw.prezzo_anteprima
    put(rg, r, 1, rw.d, F_IN, DATE); put(rg, r, 2, rw.ticker, F_IN); put(rg, r, 3, 'Buy', F_IN)
    put(rg, r, 4, int(q), F_IN, '#,##0'); put(rg, r, 5, float(px_), F_IN, USD); put(rg, r, 6, f'=IF(C{r}="Buy",1,-1)*D{r}*E{r}', fmt=USD)
    put(rg, r, 7, 0, F_IN, USD); put(rg, r, 8, rw.tipo, F_IN)
    put(rg, r, 9, (f'Initial purchase - style {sty_map[rw.ticker]}, revision score {sc_map[rw.ticker]:.2f}' if rw.tipo.endswith('(1st purchase)')
                   else 'Remaining cash (less a $1,500 buffer) in equal parts to the 4 highest-scoring stocks outside healthcare'), F_IN)
TD = pd.read_csv('dati/trade_dicembre.csv', parse_dates=['data'])
for k, rw in TD.iterrows():
    r = 5 + len(REG) + k
    put(rg, r, 1, rw.data.to_pydatetime(), F_IN, DATE); put(rg, r, 2, rw.ticker, F_IN); put(rg, r, 3, rw.tipo, F_IN)
    put(rg, r, 4, int(rw.azioni), F_IN, '#,##0'); put(rg, r, 5, float(rw.prezzo), F_IN, USD); put(rg, r, 6, f'=IF(C{r}="Buy",1,-1)*D{r}*E{r}', fmt=USD)
    put(rg, r, 7, 0, F_IN, USD); put(rg, r, 8, 'Trade', F_IN); put(rg, r, 9, rw.motivazione, F_IN)
NR = len(REG) + len(TD)
for k in range(15): 
    for c in range(1, 10): put(rg, 5 + NR + k, c, None, F_IN)
    put(rg, 5 + NR + k, 6, f'=IF(B{5+NR+k}="","",IF(C{5+NR+k}="Buy",1,-1)*D{5+NR+k}*E{5+NR+k})', fmt=USD)
ee = 4 + NR + 15; put(rg, ee + 2, 5, 'N. trades (excluding initial purchases)'); put(rg, ee + 2, 6, f'=COUNTIFS(B5:B{ee},"<>",H5:H{ee},"<>Initial portfolio*")', fill=FILL_KEY)
widths(rg, {'A': 12, 'B': 9, 'C': 9, 'D': 10, 'E': 14, 'F': 15, 'G': 12, 'H': 20, 'I': 80})

# ======================= 6.2 PERIODO DI TRADING =======================
TP = pd.read_csv('dati/prezzi_trading_close.csv', index_col=0, parse_dates=True)
TP = TP[(TP.index >= '2026-11-23') & (TP.index <= '2026-12-23')]
HELD = list(port.ticker) + [t for t in ['COP', 'ANET', 'CB'] if t not in list(port.ticker)]
FILL62 = PatternFill('solid', fgColor='F3EBDD'); GOLD = 'B08D57'
RG_A, RG_B, RG_C, RG_D, RG_F = (f'Trade_Log!${c}$5:${c}$200' for c in 'ABCDF')
# --- prezzi del periodo
tp = wb.create_sheet('T_Prices'); title(tp, '6.2 Daily closing prices in the trading period (unadjusted)',
    'Source: Yahoo Finance, UNADJUSTED closes: dividends received are recorded as cash in T_Cash_Flows (no double counting). 23/11 = before the first purchase')
head(tp, 3, 1, ['Date'] + HELD + ['SPX']); TP0 = 4; TPN = TP0 + len(TP) - 1
for i, (d, row) in enumerate(TP.iterrows()):
    put(tp, TP0 + i, 1, d.to_pydatetime(), F_IN, DATE)
    for j, c in enumerate(HELD + ['SPX']): put(tp, TP0 + i, 2 + j, round(float(row[c]), 4), F_IN, '#,##0.00')
tp.freeze_panes = 'B4'; tp.column_dimensions['A'].width = 12
# --- movimenti di cassa diversi dai trade
mv = wb.create_sheet('T_Cash_Flows'); title(mv, '6.2 Cash movements other than trades', 'Dividends credited by Investopedia on the payment date, and an adjustment for the rounded prices shown by the platform')
head(mv, 4, 1, ['Date', 'Description', 'Amount', 'How it was derived'])
MOV = [(dt.datetime(2026, 11, 24), 'Adjustment for Investopedia price rounding', 8.11, 'Cash shown by the platform after the 1st purchase (35,247.38) minus cash computed from displayed prices (35,239.27)'),
       (dt.datetime(2026, 12, 11), 'TMUS dividend (155 shares)', 181.95, 'Cash difference between 30/11 and 14/12 with no trades; ex-date 25/11, estimated payment date 11/12'),
       (dt.datetime(2026, 12, 16), 'UNH dividend (176 shares)', 407.10, 'Cash difference between 14/12 and 17/12 with no trades; ex-date 7/12, payment 16/12')]
for i, (d, ds, a, how) in enumerate(MOV):
    put(mv, 5 + i, 1, d, F_IN, DATE); put(mv, 5 + i, 2, ds, F_IN); put(mv, 5 + i, 3, a, F_IN, USD); put(mv, 5 + i, 4, how, F_IN)
put(mv, 6 + len(MOV), 2, 'Total', fill=FILL_SUB); put(mv, 6 + len(MOV), 3, f'=SUM(C5:C{4+len(MOV)})', fmt=USD, fill=FILL_SUB)
mv.cell(8 + len(MOV), 1, 'Other dividends with ex-date in the period (ELV, MCK, BLK) are paid after 18/12 and are outside the period analysed.').font = Font(name='Aptos', italic=True, color='4A5868')
widths(mv, {'A': 12, 'B': 40, 'C': 12, 'D': 100})
MV_A, MV_C = '$A$5:$A$50', '$C$5:$C$50'
# --- composizione giornaliera (formule dal registro)
tc = wb.create_sheet('T_Holdings'); title(tc, '6.2.2 i. Daily portfolio composition (shares held at end of day)',
    'Shares = purchases − sales logged up to the date (SUMIFS on Trade_Log). Cash = 1,000,000 − net purchases + cash movements')
head(tc, 3, 1, ['Date'] + HELD + ['Cash', 'N. stocks'])
for i in range(len(TP)):
    r = TP0 + i; put(tc, r, 1, f'=T_Prices!A{r}', F_LINK, DATE)
    for j, t in enumerate(HELD):
        c = L(2 + j)
        put(tc, r, 2 + j, f'=SUMIFS({RG_D},{RG_B},{c}$3,{RG_C},"Buy",{RG_A},"<="&$A{r})-SUMIFS({RG_D},{RG_B},{c}$3,{RG_C},"Sell",{RG_A},"<="&$A{r})', fmt='#,##0')
    cc = 2 + len(HELD)
    put(tc, r, cc, f'=1000000-SUMIFS({RG_F},{RG_A},"<="&$A{r})+SUMIFS(T_Cash_Flows!{MV_C},T_Cash_Flows!{MV_A},"<="&$A{r})', fmt=USD, fill=FILL62)
    put(tc, r, cc + 1, f'=COUNTIF(B{r}:{L(1+len(HELD))}{r},">0")')
tc.freeze_panes = 'B4'; tc.column_dimensions['A'].width = 12; tc.column_dimensions[L(2 + len(HELD))].width = 14
CASHC = L(2 + len(HELD)); NTC = L(3 + len(HELD))
# --- valore giornaliero e rendimenti
tv = wb.create_sheet('T_Value'); title(tv, '6.2.2 ii-iii. End-of-day value V(t) = Σ shares(i) × P(i,t) + cash   |   R(p,t) = (V(t) − V(t−1)) / V(t−1)',
    'Position values = T_Holdings × T_Prices. On 23/11 the portfolio is all cash ($1,000,000)')
head(tv, 3, 1, ['Date', 'Stock value', 'Cash', 'V(t) portfolio', 'R(p,t)', 'S&P 500', 'R(SPX,t)', 'Portfolio base 100', 'S&P 500 base 100', 'N. stocks', 'Period'])
pr = f'{L(2)}{{r}}:{L(1+len(HELD))}{{r}}'
for i in range(len(TP)):
    r = TP0 + i; d = TP.index[i]
    put(tv, r, 1, f'=T_Prices!A{r}', F_LINK, DATE)
    put(tv, r, 2, f'=SUMPRODUCT(T_Holdings!{pr.format(r=r)},T_Prices!{pr.format(r=r)})', fmt=USD)
    put(tv, r, 3, f'=T_Holdings!{CASHC}{r}', F_LINK, USD); put(tv, r, 4, f'=B{r}+C{r}', fmt=USD, fill=FILL62)
    put(tv, r, 6, f'=T_Prices!{L(2+len(HELD))}{r}', F_LINK, '#,##0.00')
    if i > 0:
        put(tv, r, 5, f'=(D{r}-D{r-1})/D{r-1}', fmt=PCT); put(tv, r, 7, f'=(F{r}-F{r-1})/F{r-1}', fmt=PCT)
        put(tv, r, 8, f'=H{r-1}*(1+E{r})', fmt='0.00'); put(tv, r, 9, f'=I{r-1}*(1+G{r})', fmt='0.00')
    else:
        put(tv, r, 8, 100, F_IN, '0.00'); put(tv, r, 9, 100, F_IN, '0.00')
    put(tv, r, 10, f'=T_Holdings!{NTC}{r}', F_LINK)
    put(tv, r, 11, 'Trading' if d <= pd.Timestamp('2026-12-18') else 'After 18/12 (check only)', F_IN)
TV18 = TP0 + int((TP.index <= '2026-12-18').sum()) - 1; TVN = TPN
for c in 'ABCDEFGHIJK':
    for rr in range(TV18 + 1, TVN + 1): tv[f'{c}{rr}'].fill = PatternFill('solid', fgColor='EEEEEE')
ch = LineChart(); ch.title = 'Trading period: actual portfolio vs S&P 500 (base 100 = 23/11)'; ch.width, ch.height = 22, 10; ch.y_axis.title = 'Base 100'
for col_, nm_ in ((8, 'Portfolio'), (9, 'S&P 500')):
    s_ = Series(Reference(tv, min_col=col_, min_row=TP0, max_row=TV18), title=nm_); s_.smooth = False; s_.graphicalProperties.line.width = 20000
    s_.graphicalProperties.line.solidFill = '0F1B2A' if col_ == 8 else '9FC6E6'; ch.series.append(s_)
ch.set_categories(Reference(tv, min_col=1, min_row=TP0, max_row=TV18)); ch.x_axis.number_format = 'dd/mm'; ch.legend.position = 'b'
tv.add_chart(ch, 'M3'); widths(tv, {'A': 12, 'B': 15, 'C': 12, 'D': 16, 'E': 10, 'F': 11, 'G': 10, 'H': 12, 'I': 12, 'J': 9, 'K': 26}); tv.freeze_panes = 'B4'
# --- statistiche e Sharpe del periodo di trading
ts = wb.create_sheet('T_Sharpe'); title(ts, '6.2.2 iv-v. Risk and risk-adjusted return in the trading period (24/11 - 18/12/2026)',
    'Annual R = (1 + average daily return)^250 − 1   |   annual σ = daily σ · √250 (STDEV.S)   |   Rf = 4% as in 6.1.11')
head(ts, 4, 1, ['Indicator', 'Actual portfolio', 'S&P 500'])
RP = f'T_Value!E{TP0+1}:E{TV18}'; RM = f'T_Value!G{TP0+1}:G{TV18}'
rows_ = [('N. daily returns', f'=COUNT({RP})', f'=COUNT({RM})', '0'),
         ('Average daily return', f'=AVERAGE({RP})', f'=AVERAGE({RM})', PCT4),
         ('Daily st. dev.', f'=_xlfn.STDEV.S({RP})', f'=_xlfn.STDEV.S({RM})', PCT),
         ('Annual return (1+mean)^250 − 1', '=(1+B6)^250-1', '=(1+C6)^250-1', PCT),
         ('Annual st. dev. σ·√250', '=B7*SQRT(250)', '=C7*SQRT(250)', PCT),
         ('Risk-free', '=Rf', '=Rf', PCT),
         ('SHARPE RATIO trading period', '=(B8-B10)/B9', '=(C8-C10)/C9', '0.00'),
         ('Holding-period return 23/11 - 18/12', f'=T_Value!D{TV18}/T_Value!D{TP0}-1', f'=T_Value!F{TV18}/T_Value!F{TP0}-1', PCT),
         ('Value on 18/12', f'=T_Value!D{TV18}', None, USD)]
for i, (lab, a, b, fm) in enumerate(rows_):
    r = 5 + i; key = 'SHARPE' in lab
    put(ts, r, 1, lab, fill=FILL_KEY if key else None).font = Font(name='Aptos', bold=key)
    put(ts, r, 2, a, F_LINK if a.startswith('=Rf') else F_CALC, fm, FILL_KEY if key else None)
    if b: put(ts, r, 3, b, F_LINK if b.startswith('=Rf') else F_CALC, fm, FILL_KEY if key else None)
c0 = 16; head(ts, c0, 1, ['Sharpe comparison (6.2.2 v)', 'Value', ''])
cmp_ = [('Initial portfolio, July-October (6.1.11)', '=Sharpe61', '0.00'), ('S&P 500, July-October (6.1.12)', '=Sharpe61_SPX', '0.00'),
        ('Actual portfolio, trading period', '=B11', '0.00'), ('S&P 500, trading period', '=C11', '0.00'),
        ('Difference actual − initial', f'=B{c0+3}-B{c0+1}', '0.00'),
        ('Initial portfolio, July-October, same daily method as 6.2', f'=((1+Statistics!E{ST0+n})^250-1-Rf)/(Statistics!I{ST0+n}*SQRT(250))', '0.00'),
        ('S&P 500, July-October, same daily method as 6.2', f'=((1+Statistics!E{ST0+n+1})^250-1-Rf)/(Statistics!I{ST0+n+1}*SQRT(250))', '0.00')]
for i, (lab, f_, fm) in enumerate(cmp_):
    put(ts, c0 + 1 + i, 1, lab); put(ts, c0 + 1 + i, 2, f_, F_LINK if 'Sharpe61' in f_ else F_CALC, fm)
ts.cell(c0 + 8, 1, 'Robustness check: 6.1.11 annualises monthly returns, 6.2 daily returns; the last two rows use the daily method for both periods.').font = Font(name='Aptos', italic=True, color='4A5868')
v0 = c0 + 10; head(ts, v0, 1, ['Reconciliation with Investopedia', 'Computed', 'Investopedia'])
put(ts, v0 + 1, 1, 'Final cash after the 17/12 trades'); put(ts, v0 + 1, 2, f'=T_Holdings!{CASHC}{TV18}', F_LINK, USD); put(ts, v0 + 1, 3, 2104.93, F_IN, USD)
put(ts, v0 + 2, 1, 'Portfolio value on 23/12 (game close)'); put(ts, v0 + 2, 2, f'=T_Value!D{TVN}', F_LINK, USD); put(ts, v0 + 2, 3, 1062578.28, F_IN, USD)
put(ts, v0 + 3, 1, '% difference on final value'); put(ts, v0 + 3, 2, f'=B{v0+2}/C{v0+2}-1', fmt='0.000%')
ts.cell(v0 + 5, 1, 'On 17/12 Investopedia showed $1,016,976.41 at intraday prices; the calculation uses closing prices, so single-day values can differ.').font = Font(name='Aptos', italic=True, color='4A5868')
bc = BarChart(); bc.title = 'Sharpe ratio: iniziale (lug-ott) vs reale (24/11-18/12)'; bc.height, bc.width = 8, 15; bc.legend = None
bc.add_data(Reference(ts, min_col=2, min_row=c0 + 1, max_row=c0 + 4)); bc.set_categories(Reference(ts, min_col=1, min_row=c0 + 1, max_row=c0 + 4)); ts.add_chart(bc, 'E4')
widths(ts, {'A': 46, 'B': 17, 'C': 15})
# --- effetto dei trade (6.2.1)
te = wb.create_sheet('T_Trade'); title(te, '6.2.1 Effect of the trades up to 18/12: stock sold vs stock bought',
    'Effect = return from the trade date to 18/12 of the stock bought minus that of the stock sold, applied to the amount reinvested')
head(te, 4, 1, ['Date', 'Sold', 'Sale price', 'Price 18/12', 'Return sold', 'Bought', 'Average cost', 'Price 18/12', 'Return bought', 'Amount reinvested', 'Effect of the switch ($)'])
pairs = [('2026-12-14', 'VLO', 'COP'), ('2026-12-17', 'MU', 'ANET'), ('2026-12-17', 'MA', 'CB')]
TD_ = pd.read_csv('dati/trade_dicembre.csv')
for i, (d, sold, bought) in enumerate(pairs):
    r = 5 + i; ps = float(TD_[(TD_.ticker == sold)].prezzo.iloc[0]); pb = float(TD_[(TD_.ticker == bought)].prezzo.iloc[0]); qb = int(TD_[(TD_.ticker == bought)].azioni.iloc[0])
    put(te, r, 1, dt.datetime.fromisoformat(d), F_IN, DATE); put(te, r, 2, sold, F_IN); put(te, r, 3, ps, F_IN, USD)
    put(te, r, 4, f'=INDEX(T_Prices!$B${TV18}:${L(1+len(HELD))}${TV18},MATCH(B{r},T_Prices!$B$3:${L(1+len(HELD))}$3,0))', F_LINK, USD); put(te, r, 5, f'=D{r}/C{r}-1', fmt=PCT)
    put(te, r, 6, bought, F_IN); put(te, r, 7, pb, F_IN, USD)
    put(te, r, 8, f'=INDEX(T_Prices!$B${TV18}:${L(1+len(HELD))}${TV18},MATCH(F{r},T_Prices!$B$3:${L(1+len(HELD))}$3,0))', F_LINK, USD); put(te, r, 9, f'=H{r}/G{r}-1', fmt=PCT)
    put(te, r, 10, qb * pb, F_IN, USD); put(te, r, 11, f'=J{r}*(I{r}-E{r})', fmt=USD, fill=FILL62)
put(te, 9, 10, 'Total', fill=FILL_SUB); put(te, 9, 11, '=SUM(K5:K7)', fmt=USD, fill=FILL_SUB)
put(te, 11, 1, 'Gain realised on sales'); put(te, 11, 6, 'MU: 125 × (817,31 − 625,50)'); put(te, 11, 11, '=125*(817.31-625.5)', fmt=USD)
widths(te, {'A': 12, 'B': 9, 'C': 13, 'D': 12, 'E': 12, 'F': 10, 'G': 14, 'H': 12, 'I': 13, 'J': 16, 'K': 18})
for ws_ in (tp, mv, tc, tv, ts, te): ws_.sheet_properties.tabColor = GOLD

# ======================= CONTROLLI =======================
ck = wb.create_sheet('Checks'); title(ck, 'Automatic consistency checks'); head(ck, 3, 1, ['Controllo', 'Value', 'Result'])
checks = [('Weights sum to 100%', f'=Portfolio!J{tr}', f'=ABS(B4-1)<0.000001'),
          ('Between 10 and 30 companies', f'=Portfolio!I{tr+5}', '=AND(B5>=10,B5<=30)'),
          ('Capital invested ≥ 95%', f'=Portfolio!I{tr+4}', '=B6>=0.95'),
          ('N. returns = N. prices - 1', f'=Statistics!D{ST0}', f'=B7=COUNT(Prices!B{R0}:B{RN})-1'),
          ('Market beta = 1', f'=Cov_Beta!D{rb}', '=ABS(B8-1)<0.000001'),
          ('Covariance matrix is symmetric', f'=Cov_Beta!C5-Cov_Beta!B6', '=ABS(B9)<1E-12'),
          ('Correlation diagonal = 1', '=Correlation!B5', '=ABS(B10-1)<0.000001'),
          ('Variance in matrix = VAR.S in Statistics', f'=Cov_Beta!B5-Statistics!H{ST0}', '=ABS(B11)<1E-12'),
          ('HPR consistent with prices', f'=Statistics!G{ST0}-(Prices!B{RN}/Prices!B{R0}-1)', '=ABS(B12)<0.000001'),
          ('6.2 Final cash = Investopedia cash (2,104.93)', f'=T_Sharpe!B{v0+1}-T_Sharpe!C{v0+1}', '=ABS(B13)<0.01'),
          ('6.2 Final value within 0.5% of Investopedia', f'=T_Sharpe!B{v0+3}', '=ABS(B14)<0.005'),
          ('6.2 Between 10 and 30 stocks on every trading day', f'=MIN(T_Value!J{TP0+1}:J{TV18})', f'=AND(B15>=10,MAX(T_Value!J{TP0+1}:J{TV18})<=30)'),
          ('6.2 Cash never negative', f'=MIN(T_Value!C{TP0}:C{TVN})', '=B16>=0'),
          ('6.2 At least 5 trades', '=COUNTIFS(Trade_Log!H5:H200,"Trade")', '=B17>=5')]
for i, (a, b, c) in enumerate(checks):
    put(ck, 4 + i, 1, a); put(ck, 4 + i, 2, b, F_LINK, '0.0000'); put(ck, 4 + i, 3, c, fill=FILL_SUB)
ck.conditional_formatting.add(f'C4:C{3+len(checks)}', CellIsRule(operator='equal', formula=['TRUE'], fill=PatternFill('solid', fgColor='C6EFCE')))
ck.conditional_formatting.add(f'C4:C{3+len(checks)}', CellIsRule(operator='equal', formula=['FALSE'], fill=PatternFill('solid', fgColor='FFC7CE')))
put(ck, 5 + len(checks), 1, 'ALL CHECKS PASSED', fill=FILL_KEY).font = Font(name='Aptos', bold=True); put(ck, 5 + len(checks), 3, f'=AND(C4:C{3+len(checks)})', fill=FILL_KEY)
widths(ck, {'A': 44, 'B': 14, 'C': 12})

order_ = ['Index', 'Portfolio', 'Selection', 'Watchlist', 'Orders', 'Trade_Log']
wb._sheets = [wb[x] for x in order_] + [w for w in wb._sheets if w.title not in order_]
for ws in wb.worksheets: ws.sheet_properties.tabColor = {'Index': NAVY, 'Checks': '3C7A5A'}.get(ws.title, '5E809C')
for ws in wb.worksheets:
    for ch in ws._charts:
        for ax in ('x_axis', 'y_axis'):
            if hasattr(ch, ax): getattr(ch, ax).delete = False
# prefisso _xlfn per le funzioni statistiche moderne (altrimenti #NAME?)
import re
FIX = re.compile(r'(?<![\w.])(VAR\.S|STDEV\.S|COVARIANCE\.S)\(')
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if isinstance(v, str) and v.startswith('='): c.value = FIX.sub(r'_xlfn.\1(', v)
            elif isinstance(v, ArrayFormula): v.text = FIX.sub(r'_xlfn.\1(', v.text)
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True)
os.makedirs('out', exist_ok=True); wb.save(OUT); print('Salvato', OUT)
