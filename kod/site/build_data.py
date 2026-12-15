# Site verisi: toast-kontrol/wordlist/k*_tum.csv -> docs/data/kN.json
# Calistir: python3 kod/site/build_data.py   (repo kokunden)
import csv,json,re,os
R=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(R))
sent=json.load(open(f'{R}/sent.json')); orn=json.load(open(f'{R}/ornek.json'))
Z4=json.load(open(f'{R}/k4_zorlar.json'))  # Kur 4 en zorlar: cümle+ipucu (13 en,14 cümle tr,15 ipucu)
LV={'A1':1,'A2':2,'B1':3,'B2':4,'C1':5,'C2':6}
cefr={}
for row in csv.reader(open(f'{ROOT}/toast-kontrol/cefr.csv',encoding='utf-8')):
    if len(row)>=2 and row[1] in LV: cefr.setdefault(row[0].lower(),LV[row[1]])
def grp(h):
    t=h.split('|')[0].strip(); m=re.match(r'(Unit|Set)(\d+)',t)
    if m: return f"{m[1]} {m[2]}"
    return {'A1':'A1 List','PIN':'PIN List','PFC':'PFC List'}.get(t.split(' ')[0],t)
for k in range(1,6):
    rows=list(csv.reader(open(f'{ROOT}/toast-kontrol/wordlist/k{k}_tum.csv',encoding='utf-8'),delimiter=';'))[1:]
    D=[]
    for r in rows:
        if len(r)<9 or not r[0].strip().isdigit(): continue
        n=int(r[0])
        cen=[c.strip() for c in r[4].split('|') if c.strip()]; ctr=[c.strip() for c in r[5].split('|')]
        col=[[e,ctr[i] if i<len(ctr) else ''] for i,e in enumerate(cen)]
        forms=[f.strip() for f in r[6].split('|') if f.strip()]
        s=None;o=0
        if k==5 and n<=188:
            s=sent.get(str(n))
            if not s: s=orn.get(str(n)); o=1 if s else 0
        w0=re.split(r'[/ (]',r[1].strip().lower())[0]
        lv=cefr.get(w0,4.5)
        row=[n,r[1],r[2],r[3],col,forms,r[7],grp(r[8]),r[8].replace('|',' · '),s[0] if s else '',s[1] if s else '',o,lv]
        z=Z4['kart'].get(str(n)) if k==4 else None
        if z: row[9:12]=[z['s'],z['f'],2]; row+= [z['en'],z['t'],z['h']]
        D.append(row)
    json.dump(D,open(f'{ROOT}/docs/data/k{k}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    print(k,len(D))
json.dump({'ad':Z4['ad'],'sira':Z4['sira']},open(f'{ROOT}/docs/data/k4zor.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
