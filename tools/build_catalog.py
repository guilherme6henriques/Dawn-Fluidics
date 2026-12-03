import json,re
from collections import Counter
parts=[]
def desc(e):
    f,s,g=e
    if f=='TF': return f'{s} tube fitting'
    if f=='TA': return f'{s} tube stub'
    nm={'NPT':'NPT','RT':'ISO tapered','RP':'ISO parallel','UNF':'UNF','MET':'metric'}[f]
    return f"{s} {'male' if g=='M' else 'female'} {nm}"
for ln in open('compact.txt').read().split('\n'):
    pn,k,g,es,pr,x=ln.split(';')
    E=[e.split(':') for e in es.split('~')]
    xd=None
    if k=='filter': v=float(x); xd={'micron': int(v) if v==int(v) else v}
    elif k=='relief': xd={'series':x}
    elif k=='check':
        m=re.search(r'-(\d+(?:/\d+)?)(?:-SC11)?$',pn); xd={'crack':m.group(1) if m else (x or None)}
    elif k=='reg': xd={'range':x}
    grp=g.split('—')
    short=grp[-1].strip()
    t=short+': '+' × '.join(desc(e) for e in E)
    if k=='reg': t=grp[-1].strip()+' regulator, '+(x or '')+', '+desc(E[0])+' ports'
    if k=='filter': t=short+', '+str(xd['micron'])+' µm: '+' × '.join(desc(e) for e in E)
    if k=='relief': t=xd['series']+' '+short+': '+' × '.join(desc(e) for e in E)
    if k=='check': t='Check valve'+(', '+xd['crack']+' psig' if xd['crack'] else '')+': '+' × '.join(desc(e) for e in E)
    if k=='ball': t='40G ball valve, '+short+': '+' × '.join(desc(e) for e in E)
    parts.append({'p':pn,'k':k,'g':(' — '.join(x.strip() for x in grp[-2:])) if k=='fit' else grp[-1].strip(),'e':[{'f':a,'s':b,'g':c} for a,b,c in E],'pr':float(pr) if pr else None,'t':t,'x':xd})
# ball valves: drop 3-way switching (need 3 ports)
parts=[p for p in parts if not (p['k']=='ball' and 'Switching' in p['g'])]
json.dump({'meta':{'date':'2026-12-03','source':'products.swagelok.com (Swagelok Nederland account)'},'parts':parts},open('catalog.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(parts),Counter(p['k'] for p in parts))
print(Counter(p['g'] for p in parts if p['k']=='fit').most_common(20))
print(sorted(Counter(e['s'] for p in parts for e in p['e'] if e['f']=='TF').items()))
# ---- hoses
import json as _j
cat=_j.load(open('catalog.json'))
def nend(sz,ty):
    sz=sz.strip(); t=ty.replace('®','')
    if 'Tube Fitting' in t: return {'f':'TF','s':sz.replace('in.','in'),'g':'F'}
    if 'Tube Adapter' in t: return {'f':'TA','s':sz.replace('in.','in'),'g':'M'}
    g='M' if t.startswith('Male') else 'F'
    if 'NPT' in t: return {'f':'NPT','s':sz.replace(' in.',''),'g':g}
    if 'ISO Tapered' in t: return {'f':'RT','s':sz.replace(' in.',''),'g':g}
    if 'ISO Parallel' in t: return {'f':'RP','s':sz.replace(' in.',''),'g':g}
    return None
H=[]
for ln in open('hoses.txt').read().split('\n'):
    pn,s1,t1,s2,t2,pr,ln_,ser=ln.split(';')
    e1,e2=nend(s1,t1),nend(s2,t2)
    if not(e1 and e2): continue
    L=float(ln_) if ln_ else None
    d=lambda e: f"{e['s']} tube fitting" if e['f']=='TF' else f"{e['s']} tube stub" if e['f']=='TA' else f"{e['s']} {'male' if e['g']=='M' else 'female'} {e['f']}"
    H.append({'p':pn,'k':'hose','g':ser,'e':[e1,e2],'pr':float(pr) if pr else None,'t':f"{ser}, {int(L) if L else '?'} in. ({round(L*2.54) if L else '?'} cm): {d(e1)} × {d(e2)}",'x':{'len':int(L)} if L else None})
cat['parts']=[p for p in cat['parts'] if p['k']!='hose']+H
_j.dump(cat,open('catalog.json','w'),separators=(',',':'),ensure_ascii=False)
print('hoses',len(H))
