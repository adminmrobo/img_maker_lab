import json,sys
from PIL import Image,ImageDraw
CARDS=sys.argv[1] if len(sys.argv)>1 else '../fruitfly-lab-gpt-image-gallery/data/cards'
# 배치 안내 그림: 색과 화풍이 섞이지 않게 회색 선만 쓴다
S=2;W=Image.new('RGB',(1024*S,1024*S),'white');d=ImageDraw.Draw(W);G=(120,120,120)
def L(*p,w=5): d.line([(x*S,y*S) for x,y in p],fill=G,width=w*S,joint='curve')
def E(x0,y0,x1,y1,w=5): d.ellipse([x0*S,y0*S,x1*S,y1*S],outline=G,width=w*S)
def R(x0,y0,x1,y1): L((x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0))
R(300,60,960,560);L((630,60),(630,560));L((300,310),(960,310));E(690,110,900,290,3);E(340,140,540,300,3);L((795,290),(795,560),w=3);L((440,300),(440,560),w=3)
L((0,660),(1024,660));L((0,960),(1024,960))
L((210,470),(180,520),(165,640),(190,740),(310,740),(335,640),(320,520),(290,470),(210,470))
for x,y in((175,330),(260,270),(335,345)): E(x-48,y-45,x+48,y+45);E(x-14,y-13,x+14,y+13,3)
L((205,372),(235,470),w=4);L((260,315),(252,470),w=4);L((315,385),(275,470),w=4)
E(400,640,560,800);R(620,580,730,770);L((620,640),(730,640),w=3)
L((790,640),(960,600),(1010,700),(960,860),(840,900),(760,820),(790,640));L((830,660),(850,860),w=3);L((890,640),(920,850),w=3);L((950,640),(965,800),w=3)
E(300,820,350,870);
for i in range(6): L((325,845),(420+i*8,850+i*6),(540+i*4,870+i*9),w=2)
W.resize((1024,1024),Image.LANCZOS).save('refs/style_layout.png')
g=json.load(open(CARDS+'/../style_groups.json'));names={}
def walk(o):
    if isinstance(o,dict):
        i=o.get('id') or o.get('key');n=o.get('name') or o.get('ko') or o.get('name_ko')
        if i and n: names[i]=n
        for k,v in o.items():
            if isinstance(v,dict) and str(k).startswith('G') and (v.get('name') or v.get('ko')): names[k]=v.get('name') or v.get('ko')
            walk(v)
    elif isinstance(o,list): [walk(x) for x in o]
walk(g)
jobs=[];lab=[]
for i in range(1,12):
    k=f'G{i:02d}';c=json.load(open(f'{CARDS}/group_{k}.json'))
    p=f'''Style reference still life, square 1:1. There are no people, no faces, no figures, no dolls and no animals anywhere in the image.
Layout: the attached image is a plain gray line guide for object positions only. Place the same objects at the same positions and sizes; do NOT draw the gray guide lines or copy their look.
Objects, identical in every version of this set: a round-bodied vase with three simple flowers on the left; a matte pale-peach ball in the center front; a clear glass of water behind it to the right; a folded piece of plain cloth with soft folds on the right; a dark silky tassel lying in front; a wooden tabletop; a window behind with two round trees outside.
Art style to demonstrate - change only these, not the objects:
Line art: {c['line_art']}.
Shading: {c['shading']}.
Lighting: {c['lighting']}.
Texture rendering: {c['texture_rendering']}.
Palette and share: {c['color_palette']}.
Tone: {c['saturation_contrast'].split(' Member ranges')[0]}
Depth: soft or crisp background treatment that suits this style, but keep the same window and trees; do not add new objects such as ornaments, snow, buildings or furniture. Light effects named above (glow, bokeh, rim light) are fine. Keep the vase, cloth, window frame, wall and table plain, with no added patterns, carvings, embroidery or trim. Where the texture line mentions hair, show it on the silky tassel.
No text, letters, numbers, logos or signatures in the image.'''
    jobs.append(dict(key=f'style_{k}',size='1024x1024',refs=['refs/style_layout.png'],prompt=p,page='refs/style',part='화풍 이미지',alt=f'{names.get(k,k)} 화풍 정물'))
    lab.append(dict(id=f'style_{k}',group=k,name_ko=names.get(k,''),summary_ko=c['ko_summary'],line_art=c['line_art'],shading=c['shading'],lighting=c['lighting'],texture=c['texture_rendering'],eyes_text_only=c['eyes'],palette=c['color_palette'],source='group style card, fruitfly-lab-gpt-image-gallery'))
open('jobs.jsonl','w').write('\n'.join(json.dumps(j,ensure_ascii=False) for j in jobs)+'\n')
json.dump(lab,open('style_labels.json','w'),ensure_ascii=False,indent=1)
print([(l['group'],l['name_ko']) for l in lab])
