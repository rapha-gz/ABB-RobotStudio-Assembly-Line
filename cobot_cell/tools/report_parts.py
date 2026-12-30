"""Writes the parts of the report that come from other files: risk tables (model.py) and RAPID listings
python report_parts.py <report folder>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model as M

OUT = sys.argv[1]
RAPID = os.path.join(HERE, '..', 'delivery', '5_RAPID')
COLOUR = {'Negligible': 'E3F1E5', 'Very low': 'EEF5DD', 'Low': 'FFF6D6', 'Significant': 'FCE4CC', 'High': 'F8CFC6', 'Very high': 'EFAFA6'}


def tex(s):
    for a, b in (('\\', r'\textbackslash '), ('%', r'\%'), ('&', r'\&'), ('_', r'\_'), ('#', r'\#'), (' deg', '°')):
        s = s.replace(a, b)
    return s


def num(v):
    return '%.0f' % v if v >= 10 else ('%.2f' % v).rstrip('0').rstrip('.')


def cell(r, k):
    return r'\cellcolor[HTML]{%s}%s, %s' % (COLOUR[r['b%d' % k]], num(r['p%d' % k]), r['b%d' % k].lower())


def write(name, s):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(s)


rows = '\n'.join(r'%d & %s & %s & %s & %s\\' % (r['no'], tex(r['title']), cell(r, 0), cell(r, 1), cell(r, 2)) for r in M.RISKS)
write('risk_summary.tex', r'''\begin{table}[!htbp]
\centering\small
\caption{Hazards and their rating.}\label{tab:risks}
\begin{tabularx}{\linewidth}{@{}rLP{2.7cm}P{2.7cm}P{2.6cm}}
\toprule
 & Hazard & Initial & 1st iteration & 2nd iteration\\ \midrule
%s
\bottomrule
\end{tabularx}
\end{table}
''' % rows)

out = []
for r in M.RISKS:
    steps = []
    for k, name, text in ((0, 'Initial', 'No measures.'), (1, '1st iteration', r['m1'] + r' \emph{' + r['w1'] + '}'), (2, '2nd iteration', r['m2'] + r' \emph{' + r['w2'] + '}')):
        steps.append(r'%s & %s & %s & %s\\' % (name, ' & '.join(num(f) for f in r['r%d' % k]), cell(r, k), tex(text.replace(r'\emph', '@')).replace('@', r'\emph')))
    head = '\n'.join(r'%s & \multicolumn{6}{>{\raggedright\arraybackslash}p{\dimexpr\linewidth-2.05cm-2\tabcolsep}@{}}{%s}\\' % (a, tex(b)) for a, b in (
        ('Type', '%s, %s' % (r['type'], r['sub'][0].lower() + r['sub'][1:])), ('Where', '%s. Affects: %s' % (r['loc'], r['target'].lower())), ('Task', r['act']), ('Description', r['desc'])))
    out.append(r'''\begin{minipage}{\linewidth}
\captionof{table}{Hazard %d. %s.}
\footnotesize
\begin{tabularx}{\linewidth}{@{}p{2.05cm}*{4}{>{\centering\arraybackslash}p{0.68cm}}P{2.35cm}L@{}}
\toprule
%s
\midrule
 & DPH & PO & PA & FE & PHR & Measures\\ \midrule
%s
\midrule
Standards & \multicolumn{6}{@{\hspace{\tabcolsep}}l@{}}{%s}\\
Safety function & \multicolumn{6}{@{\hspace{\tabcolsep}}l@{}}{%s}\\
\bottomrule
\end{tabularx}
\end{minipage}
\vspace{9pt}
''' % (r['no'], tex(r['title']), head, '\n'.join(steps), tex(r['std']), tex(r['sf'])))
write('risk_tables.tex', '\n'.join(out))


def routines(path, *names):
    s = open(os.path.join(RAPID, path), encoding='utf-8').read().replace('\r', '')
    blocks = [re.search(r'^    (PROC|TRAP) %s\b.*?^    END(PROC|TRAP)' % n, s, re.S | re.M).group(0) for n in names]
    return '\n\n'.join('\n'.join(l[4:] for l in b.split('\n')) for b in blocks) + '\n'


write('code/packcarton.txt', routines('CRB15000/CellMain.modx', 'PackCarton', 'PickCarton', 'PlaceCarton'))
write('code/safety.txt', routines('CRB15000/CellSafety_SSM.modx', 'trWarningZone', 'trProtectiveStop', 'ApplySpeed'))
write('code/stackshirt.txt', routines('IRB1300_L/LineMain.modx', 'StackShirt', 'RequestShirt'))
