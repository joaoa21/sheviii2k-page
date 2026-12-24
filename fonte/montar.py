import base64,io,os,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def b64(b,t): return f'data:{t};base64,'+base64.b64encode(b).decode()
def enc(im,m,q=80):
    im=im.copy(); im.thumbnail(m,Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=4); return b64(b.getvalue(),'image/webp')
POSES={'live':'camera','salve':'aponta','videos':'shaka','redes':'viagem'}; SKINS=('co','c','o','n')
CENAS={'live':'rua-b','salve':'praia','videos':'major-a','redes':'loja'}
def pose(p,s):
    m=Image.open(f'ref/pronto-{p}-{s}.png').convert('RGBA')
    if s=='n':
        a=m.getchannel('A'); y=840; a.paste(Image.open(f'ref/pronto-{p}-o.png').getchannel('A').crop((0,y,*m.size)),(0,y)); m.putalpha(a)
    return enc(m.crop((40,150,1777,2272)),(860,1200)),enc(m.crop((355,150,1435,1270)),(230,240))
def cena(n):
    m=Image.open(f'ref/cenas/{n}.png').convert('RGB'); return enc(m,(1800,1100),70),enc(m.crop((int(m.width*.0),0,int(m.width*.42),m.height)),(200,240),70)
def item(c): return enc(Image.open('ref/corte/itens.png').convert('RGBA').crop(c),(150,120))
def equip():
    m=Image.open('ref/corte/equip.png').convert('RGBA'); w=m.width//2; r=[]
    for x in(0,w):
        c=m.crop((x,0,x+w,m.height)); r.append(enc(c.crop(c.getchannel('A').point(lambda v:255*(v>40)).getbbox()),(130,110)))
    return r
C={'megafone':(45,535,500,1003),'tv':(590,515,1038,1010),'radio':(1122,568,1598,980),'susto':(1710,514,2094,1016),'escorpiao':(2242,528,2643,1010)}
with ThreadPoolExecutor(6) as ex:
    fp={(a,s):ex.submit(pose,p,s) for a,p in POSES.items() for s in SKINS}; fc={a:ex.submit(cena,c) for a,c in CENAS.items()}; fi={k:ex.submit(item,c) for k,c in C.items()}
    I={}
    for k,f in fp.items(): I[f'{k[0]}-{k[1]}'],I[f'r-{k[0]}-{k[1]}']=f.result()
    for k,f in fc.items(): I['cena-'+k],I['mini-'+k]=f.result()
    for k,f in fi.items(): I[k]=f.result()
I['chapeu'],I['oculos']=equip()
for k,v in dict(v1='e5sU8qx17wI',v2='lkhV1wQUuYA',v3='V4tuXv8HcZw').items(): I[k]=enc(Image.open(f'ref/thumbs/{v}.jpg').convert('RGB'),(420,240))
ic=Image.new('RGBA',(180,180),'#0b0b0d'); c=Image.open('ref/pronto-viagem-co.png').crop((500,160,1290,950)).resize((180,180),Image.LANCZOS); ic.alpha_composite(c); b=io.BytesIO(); ic.save(b,'PNG'); I['icone']=b64(b.getvalue(),'image/png')
def svg(p,m):
    s=re.sub(r'<!--.*?-->|<title>.*?</title>|\s(class|width|height|role)="[^"]*"','',open(f'pecas/{p}-{m}.svg',encoding='utf-8').read(),flags=re.S)
    s=re.sub(r'\s+',' ',s).strip()
    return s.replace('<svg','<svg aria-hidden="true"'+(' fill="currentColor"' if p=='si' else ''),1)
h=open('modelo.html',encoding='utf-8').read()
h=re.sub(r'\{\{aba:(\w+)\|([^}]+)\}\}',lambda m:f'<button class="t-tab" role="tab" id="t-{m[1]}" data-id="{m[1]}" aria-controls="p-{m[1]}" aria-selected="false"><span class="placa"><img src="{{{{img:mini-{m[1]}}}}}" alt=""></span><span class="rosto">'+''.join(f'<img data-skin="{s}" src="{{{{img:r-{m[1]}-{s}}}}}" alt="">' for s in SKINS)+f'</span><span class="rotulo">{m[2]}</span></button>',h)
h=h.replace('{{cenas}}',''.join(f'<img data-cena="{a}" src="{{{{img:cena-{a}}}}}" alt="">' for a in CENAS))
h=h.replace('{{poses}}',''.join(f'<img data-pose="{a}" data-skin="{s}" src="{{{{img:{a}-{s}}}}}" alt="">' for a in POSES for s in SKINS))
h=re.sub(r'\{\{(si|lu):([\w-]+)\}\}',lambda m:svg(m[1],m[2]),h)
h=re.sub(r'\{\{img:([\w-]+)\}\}',lambda m:I[m[1]],h)
h=re.sub(r'\{\{fonte:([\w-]+)\}\}',lambda m:b64(open(f'pecas/{m[1]}.woff2','rb').read(),'font/woff2'),h)
assert '{{' not in h
open('../index.html','w',encoding='utf-8',newline='\n').write(h)
print(len(h)//1024,'KB')
