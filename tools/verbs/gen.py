import json
from engine import conj, END, stem_of
seen={}
for l in open(__import__('os').path.join(__import__('os').path.dirname(__file__),'verbs.tsv'),encoding='utf-8'):
    p=l.rstrip('\n').split('\t')
    if p[0] not in seen: seen[p[0]]=p[1:]
def naive(v):
    cls='ir' if v.endswith('ír') else v[-2:]; st=v[:-2].replace('í','i'); E=END[cls]
    b=v.replace('í','i')
    return dict(pres=[st+e for e in E['pres']],pret=[st+e for e in E['pret']],impf=[st+e for e in E['impf']],fut=[b+e for e in ['é','ás','á','emos','éis','án']],cond=[b+e for e in ['ía','ías','ía','íamos','íais','ían']],subj=[st+e for e in E['subj']],part=st+('ado' if cls=='ar' else 'ido'),ger=st+('ando' if cls=='ar' else 'iendo'))
IRR=set('ser estar haber tener hacer ir poder decir ver dar saber querer poner venir salir traer caer oír conducir traducir caber valer andar'.split())
# RAE 2010 단음절 표기 → 대표형, 옛 표기는 정답 허용(alt)
ALT={('reír','pret',2):['rió'],('sonreír','pret',2):['sonrió'],('reír','subj',4):['riáis'],('sonreír','subj',4):['sonriáis'],('haber','pres',2):['hay'],('huir','pret',0):['huí'],('huir','pres',4):['huís']}
FIX={('huir','pret',0):'hui',('huir','pres',4):'huis'}
out=[]
for v,(ko,ja,en) in seen.items():
    f=conj(v); n=naive(v)
    for (vv,t,i),val in FIX.items():
        if vv==v: f[t][i]=val
    irr={}
    for t in ['pres','pret','impf','fut','cond','subj']:
        m=[i for i in range(6) if f[t][i]!=n[t][i]]
        if m: irr[t]=m
    for t in ['part','ger']:
        if f[t]!=n[t]: irr[t]=1
    k=stem_of(v)
    grp='irr' if v in IRR else 'stem' if (k or v=='oler') else ('spell' if irr else 'reg')
    alt={f'{t}{i}':a for (vv,t,i),a in ALT.items() if vv==v}
    o=dict(v=v,m=dict(ko=ko,ja=ja,en=en),g=grp,f={t:f[t] for t in ['pres','pret','impf','fut','cond','subj','part','ger']},x=irr)
    if alt: o['a']=alt
    out.append(o)
import collections; print(collections.Counter(o['g'] for o in out))
for o in out:
    if o['g'] in('spell','reg'): print(o['g'],o['v'],o['x'])
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__file__),'../../data/verbs_es.json'),'w'),ensure_ascii=False,separators=(',',':'))
