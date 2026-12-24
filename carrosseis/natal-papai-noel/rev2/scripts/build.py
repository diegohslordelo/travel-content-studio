# Gera slides.html. Rodar de dentro de rev2: python3 scripts/build.py
import random, math
css='''/* Layout do modelo enviado pelo Diego, com as fontes do perfil (Barlow e Barlow Condensed). */
*{box-sizing:border-box;margin:0;padding:0}
.slide{position:relative;width:1080px;height:1440px;overflow:hidden;background:radial-gradient(circle at 50% 38%,#A3282B 0,#7A1D21 42%,#4A1013 100%);color:#fff;font-family:Barlow,sans-serif}
.bg{position:absolute;inset:0;width:1080px;height:1440px}
.tag,.carta,.pol,.cx{box-shadow:0 14px 34px rgba(30,0,2,.45)}
.tag{position:absolute;left:78px;top:96px;background:#C4302A;border-radius:14px;padding:18px 26px;font:700 38px/1 "Barlow Condensed";letter-spacing:.04em;text-transform:uppercase;transform:rotate(1.5deg)}
.abs{position:absolute;left:72px;right:72px}
h1{font:800 150px/.93 "Barlow Condensed";text-transform:uppercase}
h2{font:700 88px/1 "Barlow Condensed"}
.ouro{color:#E9B765;font:500 48px/1.2 Barlow}
.pol{position:absolute;background:#fff;color:#121317;text-align:center}
.pol img{display:block;width:100%}
.pol::before{content:"";position:absolute;left:50%;top:0;background:#CDB48C;transform:translateX(-50%)}
.g{left:130px;width:820px;top:478px;padding:20px 20px 0;height:644px}
.g::before{width:142px;height:36px}
.g p{font:700 46px/92px Barlow}
.m{width:334px;height:366px;padding:14px 14px 0}
.m::before{width:140px;height:34px}
.m img{height:270px;object-fit:cover}
.m p{font:700 30px/80px Barlow;white-space:nowrap}
.cx{background:#FBF3E7;color:#121317;border-radius:24px;padding:38px 42px;font:700 46px/1.25 Barlow}
.op{height:96px;border:2px solid #ffffff55;background:#ffffff14;border-radius:18px;display:flex;align-items:center;gap:32px;padding:0 32px;font:700 46px/1 Barlow;margin-bottom:22px}
.op i{width:44px;height:44px;border:4px solid #fff;border-radius:9px}
.carta{position:absolute;left:105px;top:260px;width:860px;height:640px;background:#FBF3E7;color:#121317;transform:rotate(1.5deg);padding:86px 76px;font:500 64px/76px Barlow}
.carta::before{content:"";position:absolute;left:50%;top:0;width:200px;height:42px;background:#CDB48C;transform:translateX(-50%)}'''
def fundo(k):
    """Luzes desfocadas, neve fina e cordão de luzes contínuo entre os cards."""
    R=random.Random(20+k); s='<svg class="bg" viewBox="0 0 1080 1440"><defs><filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter><filter id="g" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="13"/></filter></defs><g filter="url(#b)">'
    for _ in range(20):
        s+=f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(100,1440)}" r="{R.randint(18,62)}" fill="{R.choice(["#FFC76B","#FF9A6B","#FFE3B0"])}" opacity="{R.uniform(.06,.2):.2f}"/>'
    s+='</g>'
    for _ in range(110):
        s+=f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(80,1440)}" r="{R.uniform(1.2,4.2):.1f}" fill="#fff" opacity="{R.uniform(.25,.75):.2f}"/>'
    y=lambda x: 14+34*math.sin(math.pi*(x%540)/540)
    s+='<polyline fill="none" stroke="#2A0A0B" stroke-width="4" points="'+' '.join(f'{x},{y(x):.1f}' for x in range(0,1081,12))+'"/>'
    for j,x in enumerate(range(45,1080,90)):
        c=['#FFD27A','#FF6B57','#8FD694'][j%3]; a=y(x)+16
        s+=f'<circle cx="{x}" cy="{a:.0f}" r="24" fill="{c}" opacity=".6" filter="url(#g)"/><rect x="{x-5}" y="{a-17:.0f}" width="10" height="9" fill="#2A0A0B"/><ellipse cx="{x}" cy="{a+3:.0f}" rx="9" ry="13" fill="{c}"/>'
    return s+'</svg>'
def ped(n,tag,l2,img,nome,txt,r):
    return f'''<section class="slide"><div class="tag">Pedido 0{n} • {tag}</div>
<div class="abs" style="top:198px"><p class="ouro">Acho que mereço</p><h2>uma viagem com tudo pago<br>{l2}</h2></div>
<div class="pol g" style="transform:rotate({r}deg)"><img src="fotos/{img}.jpg"><p>{nome}</p></div>
<div class="abs cx" style="top:1146px;padding:28px 40px;font-size:44px">{txt}</div></section>'''
mini=lambda x,y,r,o,i,n:f'<div class="pol m" style="left:{x}px;top:{y}px;transform:rotate({r}deg)"><img style="object-position:{o}" src="fotos/{i}.jpg"><p>{n}</p></div>'
body='\n'.join([
 '<section class="slide"><div class="tag">Minha cartinha de Natal</div><div class="abs" style="top:216px"><h1 style="font-size:176px">Querido<br>Papai<br>Noel...</h1><p style="font:700 52px/1.2 Barlow;margin-top:26px">Eu só quero 3 viagens<br>com tudo pago em 2027.</p></div>'
 +mini(34,970,-4,'25%','noronha','Fernando de Noronha')+mini(382,940,2.5,'53%','orlando','Disney de Orlando')+mini(708,970,-3.5,'96%','japao','Japão')+'</section>',
 '<section class="slide"><div class="tag">Antes do pedido...</div><div class="carta">Prometo que me<br>comportei<br><b style="color:#C4302A;font:700 92px/104px Barlow">muito bem</b><br>esse ano...<br><b style="display:block;margin-top:44px;font-size:50px">— Diego</b></div><div class="abs" style="top:990px"><h2>...quase o ano todo.</h2><p style="font:500 48px/1.3 Barlow;margin-top:20px">E ainda ensinei o povo a viajar bem sem gastar à toa. Isso conta, né?</p></div></section>',
 ped(1,'Brasil','pra Fernando de Noronha','noronha','Fernando de Noronha','Porque é um paraíso aqui no Brasil... mas com preço de viagem internacional.',2.5),
 ped(2,'Estados Unidos','pra Disney de Orlando','orlando','Disney de Orlando','Porque já conheci a de Paris. Agora quero a de Orlando sem converter dólar a cada lanche.',-2.5),
 ped(3,'Ásia','pro Japão','japao','Japão','Porque é o outro lado do mundo: Tóquio, Kyoto, Monte Fuji e comida boa em cada esquina.',2.5),
 '<section class="slide"><div class="tag">Papai Noel, decide aí</div><div class="abs" style="top:208px"><h2 style="font-size:124px;font-weight:800;line-height:.95">Pode escolher<br>qualquer uma.</h2><p class="ouro" style="margin:16px 0 40px">Eu não sou exigente.</p><div class="op"><i></i>Fernando de Noronha</div><div class="op"><i></i>Disney de Orlando</div><div class="op"><i></i>Japão</div><div class="cx" style="margin-top:44px;font-size:50px">E você: se pudesse pedir UMA viagem com tudo pago em 2027, pra onde seria?</div><p style="margin:44px auto 0;width:max-content;background:#C4302A;border-radius:50px;padding:26px 48px;font:700 46px/1 Barlow">Comenta aqui embaixo</p></div></section>'])
for k in range(6): body=body.replace('<section class="slide"><div','<section class="slide">'+fundo(k)+'<div',1)
open('slides.html','w').write(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><link rel="stylesheet" href="fonts/fonts.css"><style>\n{css}\n</style><body>\n{body}\n</body></html>')
