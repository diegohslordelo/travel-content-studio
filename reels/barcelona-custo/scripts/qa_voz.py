"""Folha de QA dos cortes da voz (desde a REV4): espectrograma de ±0,4 s do bruto em cada ponta de cada pedaço da voz
decupada, com o corte novo (ciano), o corte de edicao.json (laranja), as palavras do alinhamento e a energia.
Uso (de dentro de reels/barcelona-custo/, depois de preparar.py): VARIANTE=original python3 scripts/qa_voz.py
Saída: <REV>/qa_frames/voz_cortes_<variante>.jpg"""
import json, sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import spectrogram
sys.path.insert(0,"scripts")
import variante as V
REV = os.environ.get("REV", "rev4")
from aperto import envoltoria, H, SR
e=V.edicao(); A=e["audio"]; C=json.load(open("_tmp/cortes.json"))
tre=json.load(open(f"_tmp/{V.VAR}/trechos.json"))
def le(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f"fonte/voz/{f}.m4a","-ac","1","-ar",str(SR),"-af",f"highpass=f={A['passa_alta_hz']},{A['afftdn']}","-f","f32le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,dtype=np.float32).astype(np.float64)
bordas=[]
for t in tre:
    a,b=t["trecho_edicao"]
    bordas.append((t,"início",t["in"],a))
    bordas.append((t,"fim",t["out"],b))
fn=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
Wd,Hd=420,170; cols=4; rows=(len(bordas)+cols-1)//cols; top=70
G=Image.new("RGB",(cols*(Wd+8),top+rows*(Hd+24)),(15,15,15)); d=ImageDraw.Draw(G)
d.text((6,6),f"{REV.upper()} · voz {V.VAR}: cada ponta de pedaço, ±0,4 s do bruto. Ciano = corte novo · laranja = corte de edicao.json (o de antes) · verde/vermelho = início/fim das palavras (alinhamento)",fill=(255,255,255),font=fn)
d.text((6,28),"Linha branca = energia da voz; linha azul = limiar de silêncio (piso + 12 dB). O corte novo fica sempre no silêncio, depois da última energia da fala e antes da primeira.",fill=(200,200,200),font=fn)
cache={}
for i,(t,tipo,c,orig) in enumerate(bordas):
    if t["fonte"] not in cache:
        x=le(t["fonte"]); cache[t["fonte"]]=(x,np.percentile(envoltoria(x),5))
    x,fl=cache[t["fonte"]]
    t0=max(0,c-0.4); t1=min(len(x)/SR,c+0.4); seg=x[int(t0*SR):int(t1*SR)]
    f,tt,S=spectrogram(seg,fs=SR,nperseg=1024,noverlap=960)
    S=10*np.log10(S+1e-16)[f<=12000]; v=np.clip((S+130)/100,0,1)[::-1]
    im=Image.fromarray((np.stack([v**0.8,v**1.6,v**3],axis=2)*255).astype(np.uint8)).resize((Wd,Hd))
    X=(i%cols)*(Wd+8); Y=top+(i//cols)*(Hd+24)+20; G.paste(im,(X,Y))
    px=lambda tm:X+int((tm-t0)/(t1-t0)*Wd)
    en=envoltoria(seg)
    d.line([(px(t0+k*H/SR+0.005),Y+Hd-int(np.clip((q+80)/80,0,1)*Hd)) for k,q in enumerate(en)],fill=(255,255,255))
    yth=Y+Hd-int(np.clip((fl+12+80)/80,0,1)*Hd); d.line([(X,yth),(X+Wd,yth)],fill=(120,120,255))
    for w in C[t["fala"]]["palavras"]:
        if t0<w["ini"]<t1: d.line([(px(w["ini"]),Y),(px(w["ini"]),Y+Hd)],fill=(0,255,0))
        if t0<w["fim"]<t1: d.line([(px(w["fim"]),Y),(px(w["fim"]),Y+Hd)],fill=(255,60,60))
    interna = abs(c-orig) > 0.3
    if t0<orig<t1 and not interna: d.line([(px(orig),Y+Hd-34),(px(orig),Y+Hd)],fill=(255,170,0),width=4)
    d.line([(px(c),Y),(px(c),Y+Hd)],fill=(0,255,255),width=2)
    rot = f"{t['trecho']} {tipo}: {c:.3f} s " + ("(pausa interna cortada)" if interna else f"(antes {orig:.2f}, {1000*(c-orig):+.0f} ms)")
    d.text((X+2,Y-19),rot,fill=(255,255,0),font=fn)
os.makedirs(f"{REV}/qa_frames",exist_ok=True)
out=f"{REV}/qa_frames/voz_cortes_{V.VAR}.jpg"; G.save(out,quality=85); print(out,G.size,len(bordas))
