import json,logging,sys
logging.disable(logging.CRITICAL)
from engine import conj
from verbecc import CompleteConjugator
cg=CompleteConjugator(lang='es')
PR=['yo','tú','él','nosotros','vosotros','ellos']
MAP={'pres':('indicativo','presente'),'pret':('indicativo','pretérito-perfecto-simple'),'impf':('indicativo','pretérito-imperfecto'),'fut':('indicativo','futuro'),'cond':('condicional','presente'),'subj':('subjuntivo','presente'),'perf':('indicativo','pretérito-perfecto-compuesto'),'plus':('indicativo','pretérito-pluscuamperfecto')}
def vbc(v):
    r=json.loads(str(cg.conjugate(v)))['moods']; o={}
    for k,(m,t) in MAP.items():
        L=r[m][t]; o[k]=[]
        for p in PR:
            e=[x for x in L if x['pr']==p][0]['c']
            o[k].append([c.split(' ',1)[1] for c in e])
    o['part']=r['participo']['participo'][0]['c']
    o['ger']=r['gerundio']['gerundio'][0]['c']
    return o
seen=[];rows=[]
for line in open(__import__('os').path.join(__import__('os').path.dirname(__file__),'verbs.tsv'),encoding='utf-8'):
    v=line.split('\t')[0]
    if v in seen: continue
    seen.append(v)
vb={}; diffs=0
for v in seen:
    a=conj(v)
    try: b=vbc(v)
    except Exception as e: print('VBC FAIL',v,e); continue
    vb[v]=b
    for k in a:
        A=a[k] if isinstance(a[k],list) else [a[k]]
        B=b[k]
        for i,x in enumerate(A):
            bb=B[i] if k not in('part','ger') else B
            bb=bb if isinstance(bb,list) else [bb]
            if x not in bb: diffs+=1; print(v,k,i,'mine=',x,'verbecc=',bb)
print('verbs',len(seen),'diffs',diffs)

