"""표정 구조도(S2)를 원본과 같은 자리의 투명하지 않은 흰 바탕 PNG로 저장한다. python tools/make_face_png.py (cairosvg 필요)"""
import json,io,os,cairosvg
from PIL import Image
from face_text import svg,frame
DAY='2026-12-27'
for l in open(f'labels/original/{DAY}/all.jsonl',encoding='utf-8'):
    x=json.loads(l);W,H=x['image_size'];s=''.join(svg(f,W,H,max(frame(f,W,H)[2]/170,1.6),f'c{i}') for i,f in enumerate(x['faces']))
    b=cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#fff"/>{s}</svg>'.encode())
    d=f'structure/{DAY}/{x["id"]}';os.makedirs(d,exist_ok=True);Image.open(io.BytesIO(b)).convert('RGB').quantize(32).save(d+'/s2_face.png')
