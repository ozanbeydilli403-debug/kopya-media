# docs/index.html + 5 kur sayfası = bas.html + stil.css + govde.html   (python3 kod/site/birlestir.py)
import os
R=os.path.dirname(os.path.abspath(__file__));D=os.path.join(os.path.dirname(os.path.dirname(R)),'docs')
r=lambda f:open(os.path.join(R,f),encoding='utf-8').read()
U='https://ozanbeydilli403-debug.github.io/kopya-media/'
ANA=dict(slug='',kur=0,title='Prep Çocuğu | Bilkent Hazırlık Wordlist, CAT Kelimeleri ve Quiz',
  desc="Prep Çocuğu: Bilkent hazırlık (prep) öğrencileri için 5 kurun ELPP wordlist'i. Türkçe anlamlar, tekrar kartları, CAT vocabulary quizleri, grammar ve kısa filmler. Ücretsiz.",
  h1="Wordlist'i <span>dizi izleyerek</span> tekrar et.")
K=[('elementary',1,'Elementary','ELM','A1–A2'),('pre-intermediate',2,'Pre-Intermediate','PIN','A2'),('intermediate',3,'Intermediate','INT','B1'),('upper-intermediate',4,'Upper-Intermediate','UPP','B1+'),('pre-faculty',5,'Pre-Faculty','PFC','B2')]
S=[ANA]+[dict(slug=s,kur=k,title=f'Bilkent Prep {n} Wordlist ({c}) | Kelimeler ve CAT Quiz – Prep Çocuğu',
  desc=f"Bilkent hazırlık {k}. kur {n} ({c}, {e}) wordlist'inin tamamı: Türkçe anlamlar, kalıplar, tekrar kartları ve CAT vocabulary quizi. Ücretsiz.",
  h1=f"{n} wordlist'ini <span>dizi izleyerek</span> tekrar et.") for s,k,n,c,e in K]
bas,css,gov=r('bas.html'),r('stil.css'),r('govde.html')
for p in S:
  b=bas.replace('{{TITLE}}',p['title']).replace('{{DESC}}',p['desc']).replace('{{URL}}',U+p['slug'])
  h=b+'<style>'+css+'</style>\n</head>\n<body>\n'+gov.replace('{{H1}}',p['h1']).replace('{{KUR0}}',str(p['kur']))+'</body>\n</html>\n'
  assert '{{' not in h
  open(os.path.join(D,(p['slug'] or 'index')+'.html'),'w',encoding='utf-8').write(h)
open(os.path.join(D,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{U}{p["slug"]}</loc></url>\n' for p in S)+'</urlset>\n')
print('ok',len(S))
