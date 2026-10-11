import sys,re,html
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.tables=[]; s.cur=None; s.row=None; s.cell=None; s.depth=0
    def handle_starttag(s,t,a):
        if t=='table': s.depth+=1; s.cur=[] if s.depth==1 else s.cur
        elif t=='tr' and s.cur is not None: s.row=[]
        elif t in('td','th') and s.row is not None: s.cell=[]
    def handle_endtag(s,t):
        if t in('td','th') and s.cell is not None:
            x=re.sub(r'\s+',' ',''.join(s.cell)).strip(); s.row.append(x); s.cell=None
        elif t=='tr' and s.row is not None:
            r=[c for c in s.row if c not in('','$','%',')')]
            if r: s.cur.append(r)
            s.row=None
        elif t=='table':
            s.depth-=1
            if s.depth==0: s.tables.append(s.cur); s.cur=None
    def handle_data(s,d):
        if s.cell is not None: s.cell.append(d)
p=P(); p.feed(open(sys.argv[1],encoding='utf-8',errors='ignore').read())
kw=re.compile(sys.argv[2],re.I)
for i,t in enumerate(p.tables):
    txt=' '.join(' '.join(r) for r in t)
    if kw.search(txt) and len(t)>2:
        print(f'--- table {i} ({len(t)} rows)')
        for r in t[:40]: print(' | '.join(r)[:220])
