# 독립 검증용 스페인어 활용 엔진 (규칙 + 불규칙 덮어쓰기). verbecc·mlconjug3와 대조한다.
# 인칭 순서: yo, tú, él, nosotros, vosotros, ellos
import unicodedata
P = 6
END = {
 'ar': dict(pres=['o','as','a','amos','áis','an'], pret=['é','aste','ó','amos','asteis','aron'], impf=['aba','abas','aba','ábamos','abais','aban'], subj=['e','es','e','emos','éis','en']),
 'er': dict(pres=['o','es','e','emos','éis','en'], pret=['í','iste','ió','imos','isteis','ieron'], impf=['ía','ías','ía','íamos','íais','ían'], subj=['a','as','a','amos','áis','an']),
 'ir': dict(pres=['o','es','e','imos','ís','en'], pret=['í','iste','ió','imos','isteis','ieron'], impf=['ía','ías','ía','íamos','íais','ían'], subj=['a','as','a','amos','áis','an']),
}
FUT = ['é','ás','á','emos','éis','án']; COND = ['ía','ías','ía','íamos','íais','ían']
HABER = dict(pres=['he','has','ha','hemos','habéis','han'], impf=['había','habías','había','habíamos','habíais','habían'])

def rep_last(s, a, b):
    i = s.rfind(a); return s[:i] + b + s[i+len(a):] if i >= 0 else s

# 어간 변화: (현재형 변화, -ir 약변화)
STEM = {
 'ie': ['pensar','empezar','comenzar','cerrar','despertar','entender','perder','encender','querer','tener','venir','sentir','preferir','mentir','divertir'],
 'ue': ['poder','contar','encontrar','recordar','costar','mostrar','probar','almorzar','volar','soñar','mover','volver','devolver','resolver','dormir','morir'],
 'i': ['pedir','seguir','servir','repetir','vestir','elegir','decir','reír','sonreír'],
 'jug': ['jugar'],
}
def stem_of(v):
    for k, L in STEM.items():
        if v in L: return k
    return None

def change_stem(stem, kind):
    # 마지막 e/o 를 바꾼다
    if kind == 'ie': return rep_last(stem, 'e', 'ie')
    if kind == 'ue': return rep_last(stem, 'o', 'ue')
    if kind == 'i': return rep_last(stem, 'e', 'i')
    if kind == 'jug': return rep_last(stem, 'u', 'ue')
    return stem
def weak(stem, kind):  # -ir 약변화 e>i, o>u
    if kind in ('ie', 'i'): return rep_last(stem, 'e', 'i')
    if kind == 'ue': return rep_last(stem, 'o', 'u')
    return stem

STRONG_PRET = {  # 강변화 점과거 어간
 'tener':'tuv','estar':'estuv','andar':'anduv','poder':'pud','poner':'pus','saber':'sup','caber':'cup','haber':'hub','querer':'quis','venir':'vin','hacer':'hic','decir':'dij','traer':'traj','conducir':'conduj','traducir':'traduj'}
FUT_STEM = {'tener':'tendr','poner':'pondr','venir':'vendr','salir':'saldr','valer':'valdr','poder':'podr','saber':'sabr','caber':'cabr','haber':'habr','querer':'querr','hacer':'har','decir':'dir'}
PART = {'abrir':'abierto','escribir':'escrito','romper':'roto','cubrir':'cubierto','descubrir':'descubierto','morir':'muerto','volver':'vuelto','devolver':'devuelto','resolver':'resuelto','poner':'puesto','ver':'visto','hacer':'hecho','decir':'dicho'}
YO_G = {'tener':'tengo','venir':'vengo','poner':'pongo','salir':'salgo','hacer':'hago','decir':'digo','traer':'traigo','caer':'caigo','oír':'oigo','valer':'valgo','conocer':'conozco','parecer':'parezco','nacer':'nazco','ofrecer':'ofrezco','crecer':'crezco','conducir':'conduzco','traducir':'traduzco','caber':'quepo','saber':'sé','ver':'veo','dar':'doy','estar':'estoy','ir':'voy','ser':'soy','haber':'he','seguir':'sigo','elegir':'elijo','coger':'cojo','escoger':'escojo','dirigir':'dirijo'}

def strip_acc(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

def conj(v):
    cls = 'ir' if v.endswith('ír') else v[-2:]
    stem = v[:-2]; E = END[cls]; k = stem_of(v)
    out = {}
    # ---- 현재
    pres = [stem + e for e in E['pres']]
    if k:
        for i in (0,1,2,5): pres[i] = change_stem(stem, k) + E['pres'][i]
    if v.endswith('uir') and not v.endswith('guir'):
        for i in (0,1,2,5): pres[i] = stem + 'y' + E['pres'][i]
    if v in ('enviar',):
        for i in (0,1,2,5): pres[i] = stem[:-1] + 'í' + E['pres'][i]
    if v in ('continuar',):
        for i in (0,1,2,5): pres[i] = stem[:-1] + 'ú' + E['pres'][i]
    if v in YO_G: pres[0] = YO_G[v]
    if v == 'seguir': pres = ['sigo','sigues','sigue','seguimos','seguís','siguen']
    if v in ('reír','sonreír'):
        p = v[:-4]; pres = [p+'río',p+'ríes',p+'ríe',p+'reímos',p+'reís',p+'ríen']
    if v == 'oler': pres = ['huelo','hueles','huele','olemos','oléis','huelen']
    FULL_PRES = {'ser':['soy','eres','es','somos','sois','son'],'estar':['estoy','estás','está','estamos','estáis','están'],'ir':['voy','vas','va','vamos','vais','van'],
      'haber':['he','has','ha','hemos','habéis','han'],'dar':['doy','das','da','damos','dais','dan'],'ver':['veo','ves','ve','vemos','veis','ven'],
      'oír':['oigo','oyes','oye','oímos','oís','oyen'],'decir':['digo','dices','dice','decimos','decís','dicen'],'caer':['caigo','caes','cae','caemos','caéis','caen']}
    if v in FULL_PRES: pres = FULL_PRES[v]
    out['pres'] = pres
    # ---- 점과거
    if v in STRONG_PRET:
        s = STRONG_PRET[v]; j = s.endswith('j')
        pret = [s+'e', s+'iste', s+('o' if v!='hacer' else ''), s+'imos', s+'isteis', s+('eron' if j else 'ieron')]
        if v == 'hacer': pret[2] = 'hizo'
    else:
        pret = [stem + e for e in E['pret']]
        if cls == 'ir' and k in ('ie','ue','i'):
            pret[2] = weak(stem, k) + 'ió'; pret[5] = weak(stem, k) + 'ieron'
        if v.endswith('car'): pret[0] = stem[:-1] + 'qué'
        if v.endswith('gar'): pret[0] = stem + 'ué'
        if v.endswith('zar'): pret[0] = stem[:-1] + 'cé'
        # 모음+er/ir → y
        if v in ('leer','creer','caer','oír') or (v.endswith('uir') and not v.endswith('guir')):
            b = stem
            pret[2] = b + 'yó'; pret[5] = b + 'yeron'
            if not v.endswith('uir'):
                pret[1] = b+'íste'; pret[3] = b+'ímos'; pret[4] = b+'ísteis'
        if v in ('reír','sonreír'):
            p = v[:-4]; pret = [p+'reí',p+'reíste',p+'rio',p+'reímos',p+'reísteis',p+'rieron']
    FULL_PRET = {'ser':['fui','fuiste','fue','fuimos','fuisteis','fueron'],'ir':['fui','fuiste','fue','fuimos','fuisteis','fueron'],
      'dar':['di','diste','dio','dimos','disteis','dieron'],'ver':['vi','viste','vio','vimos','visteis','vieron']}
    if v in FULL_PRET: pret = FULL_PRET[v]
    out['pret'] = pret
    # ---- 불완료
    impf = [stem + e for e in E['impf']]
    FULL_IMPF = {'ser':['era','eras','era','éramos','erais','eran'],'ir':['iba','ibas','iba','íbamos','ibais','iban'],'ver':['veía','veías','veía','veíamos','veíais','veían']}
    if v in FULL_IMPF: impf = FULL_IMPF[v]
    if v in ('reír','sonreír'): impf = [v[:-2]+'ía'.replace('ía','ía')[0:0]+x for x in []] or [v[:-4]+'re'+e for e in END['ir']['impf']]
    if v == 'oír': impf = ['o'+e for e in END['ir']['impf']]
    out['impf'] = impf
    # ---- 미래·조건
    base = v.replace('í', 'i') if v in ('oír','reír','sonreír') else v
    fs = FUT_STEM.get(v, base)
    out['fut'] = [fs + e for e in FUT]; out['cond'] = [fs + e for e in COND]
    # ---- 접속법 현재: 직설법 yo 형에서
    SUBJ = {'ser':'se','estar':'esté','ir':'vay','haber':'hay','saber':'sep','dar':'dé','ver':'ve'}
    se = END[cls]['subj']
    if v == 'estar': subj = ['esté','estés','esté','estemos','estéis','estén']
    elif v == 'dar': subj = ['dé','des','dé','demos','deis','den']
    elif v == 'ser': subj = ['sea','seas','sea','seamos','seáis','sean']
    elif v == 'ir': subj = ['vaya','vayas','vaya','vayamos','vayáis','vayan']
    elif v == 'haber': subj = ['haya','hayas','haya','hayamos','hayáis','hayan']
    elif v == 'saber': subj = ['sepa','sepas','sepa','sepamos','sepáis','sepan']
    elif v == 'ver': subj = ['vea','veas','vea','veamos','veáis','vean']
    elif v in ('reír','sonreír'):
        p = v[:-4]; subj = [p+'ría',p+'rías',p+'ría',p+'riamos',p+'riais',p+'rían']
    elif v == 'oler': subj = ['huela','huelas','huela','olamos','oláis','huelan']
    else:
        yo = pres[0]; ys = yo[:-1] if yo.endswith('o') else yo
        if v == 'caber': ys = 'quep'
        if v.endswith('car'): ys = ys[:-1] + 'qu'
        if v.endswith('gar'): ys = ys + 'u'
        if v.endswith('zar'): ys = ys[:-1] + 'c'
        subj = [ys + e for e in se]
        if k:  # nos/vos: -ar/-er 원래 어간, -ir 약변화
            ns = weak(stem, k) if cls == 'ir' else stem
            if v.endswith('car'): ns = ns[:-1]+'qu'
            if v.endswith('gar'): ns = ns+'u'
            if v.endswith('zar'): ns = ns[:-1]+'c'
            if v == 'seguir': ns = 'sig'
            if v == 'elegir': ns = 'elij'
            if v in YO_G and k in ('ie','ue') and cls != 'ir' and YO_G[v].endswith('go'): ns = YO_G[v][:-1]  # tengamos, vengamos
            if v in ('tener','venir','decir'): ns = YO_G[v][:-1]
            subj[3] = ns + se[3]; subj[4] = ns + se[4]
        if v == 'enviar': subj = ['envíe','envíes','envíe','enviemos','enviéis','envíen']
        if v == 'continuar': subj = ['continúe','continúes','continúe','continuemos','continuéis','continúen']
    out['subj'] = subj
    # ---- 분사
    if v in PART: part = PART[v]
    elif v in ('leer','creer','caer','oír','traer','reír','sonreír'): part = stem.replace('í','i') + 'ído' if v not in ('reír','sonreír') else v[:-4]+'reído'
    else: part = stem + ('ado' if cls == 'ar' else 'ido')
    if v == 'oír': part = 'oído'
    out['part'] = part
    # ---- 현재분사
    GER = {'ir':'yendo','poder':'pudiendo','decir':'diciendo','venir':'viniendo','reír':'riendo','sonreír':'sonriendo','oír':'oyendo','leer':'leyendo','creer':'creyendo','caer':'cayendo','traer':'trayendo','huir':'huyendo','construir':'construyendo'}
    if v in GER: ger = GER[v]
    elif cls == 'ar': ger = stem + 'ando'
    elif cls == 'ir' and k: ger = weak(stem, k) + 'iendo'
    else: ger = stem + 'iendo'
    out['ger'] = ger
    out['perf'] = [h + ' ' + part for h in HABER['pres']]
    out['plus'] = [h + ' ' + part for h in HABER['impf']]
    return out
