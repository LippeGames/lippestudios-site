# Imagens 1200x675 dos cartoes de Wobbletray, Bouncapult e Tombatolo (telas reais do jogo, arte provisoria).
# Quando a arte final chegar, trocar img/<jogo>.jpg pela arte de verdade. Uso: python ferramentas/cartao_novos.py
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
P="D:/UnityProjects/"; L=P+"Gulpaburp/Assets/Resources/Letra/letra.ttf"; ESC=(38,20,70); CREME=(255,247,226); AM=(255,222,84)
J={"wobbletray":("Wobbletray",(38,140,132),[("Wobbletray/fotos_do_teste/5_quase_caindo.png",(60,560,1020,1900)),("Wobbletray/fotos_do_teste/6_voando.png",(60,500,1020,1840))]),
   "bouncapult":("Bouncapult",(104,48,170),[("Bouncapult/fotos_do_teste/14_lobby_en_curto.png",(90,410,990,1430)),("Bouncapult/fotos_do_teste/17_dica_en_curto.png",(90,560,990,1430))]),
   "tombatolo":("Tombatolo",(236,84,150),[("Tombatolo/fotos_do_teste/05_pancada.png",(60,300,1020,1640)),("Tombatolo/fotos_do_teste/08_girador.png",(60,860,1020,1640))])}
for n,(t,c,fs) in J.items():
    g=Image.linear_gradient("L").resize((1200,675)); b=Image.composite(Image.new("RGB",(1200,675),tuple(int(v*.55) for v in c)),Image.new("RGB",(1200,675),c),g)
    f=ImageFont.truetype(L,68)
    d=ImageDraw.Draw(b); d.multiline_text((212,337),t,font=f,fill=AM,anchor="mm",align="center",spacing=14,stroke_width=7,stroke_fill=ESC)
    for k,(a,r) in enumerate(fs):
        w,h=355,595; x,y=430+k*380,40; i=Image.open(P+a).convert("RGB").crop(r); e=max(w/i.width,h/i.height); i=i.resize((round(i.width*e),round(i.height*e)),Image.LANCZOS)
        o=(i.width-w)//2; i=i.crop((o,0,o+w,h)); m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),28,fill=255)
        d.rounded_rectangle((x-7,y-7,x+w+6,y+h+6),34,fill=CREME); b.paste(i,(x,y),m)
    b.save(f"{R}/img/{n}.jpg",quality=88)
