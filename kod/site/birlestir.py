# docs/index.html = bas.html + stil.css + govde.html   (python3 kod/site/birlestir.py)
import os
R=os.path.dirname(os.path.abspath(__file__));D=os.path.join(os.path.dirname(os.path.dirname(R)),'docs')
r=lambda f:open(os.path.join(R,f),encoding='utf-8').read()
open(os.path.join(D,'index.html'),'w',encoding='utf-8').write(r('bas.html')+'<style>'+r('stil.css')+'</style>\n</head>\n<body>\n'+r('govde.html')+'</body>\n</html>\n')
print('ok')
