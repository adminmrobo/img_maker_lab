"""완성된 그림의 라벨과 장면 문장(scenes.txt)으로 글만으로 완결되는 프롬프트를 만든다. 저장소 맨 위에서 python tools/make_prompts.py"""
import json,re,colorsys
from face_text import comment
DAY='2026-12-27';P=f'prompts/original/{DAY}'
S={l.split('|')[0]:l.rstrip('\n').split('|')[1:] for l in open(f'{P}/scenes.txt',encoding='utf-8') if l.strip()}
LB=[json.loads(l) for l in open(f'labels/original/{DAY}/all.jsonl',encoding='utf-8')]
CH=dict(
 haru='long pink hair with two round buns on top, one curved loose strand between the buns, a dark navy blue streak down the center of the bangs and navy strands in the long hair, bright blue eyes',
 sia='very long straight black hair with side-swept bangs, calm gray eyes and small silver teardrop earrings',
 moa='long wavy ash-beige hair with soft bangs, warm amber eyes and a white ribbon bow on the side of her head',
 teacher='full, softly layered chin-length bob in dark navy blue with loose side-swept bangs, gentle almond-shaped gray eyes with relaxed upper lids')
COL=dict(haru='pink-haired',sia='black-haired',moa='beige-haired')
EX={'개운함, 옅은 미소':'refreshed, with a faint smile','설렘':'softly excited','반가움':'happy to see someone','집중':'focused','차분함':'calm','즐거움':'cheerful','환한 웃음':'a bright open smile','여유 있는 자신감':'relaxed confidence','상쾌함':'fresh and lively','은은한 미소':'a subtle smile','포근함':'cozy and content','뿌듯함':'quietly proud','도도함':'cool and poised','골똘함':'thoughtful','친절함':'kind','침착함':'composed','자신 있는 웃음':'a confident smile','다정함':'warm and friendly','차가운 여유':'cool composure','감탄':'quiet wonder','시원함':'refreshed and free','그리움':'wistful','편안함':'relaxed','당당함':'confident','신남':'excited and joyful','집중한 즐거움':'happily focused','나른한 만족':'drowsy contentment','기대':'expectant','도도한 미소':'a cool, poised smile','서늘함':'cold and serene','엄숙함':'solemn','열정':'passionate','비밀스러움':'mysterious, with a slight smile','결의':'determined','자신감':'confident','환한 웃음, 입 벌림':'a bright open-mouthed smile','옆을 보며 웃음':'smiling while looking to the side','윙크, 활짝 웃음':'a wink with a wide open smile','차분함, 생각에 잠김':'calm and lost in thought','여유 있는 옅은 미소':'a relaxed faint smile','부드러운 미소':'a soft smile','집중, 도도함':'focused and poised','눈을 내리깐 미소':'a gentle smile with lowered eyes','함께 웃음':'laughing together','온화한 미소':'a warm, gentle closed-mouth smile','평온한 미소':'a peaceful smile','결연함':'resolute','포근한 미소':'a cozy smile','느긋한 미소':'an easygoing smile','담담함, 입 조금 벌림':'calm, lips slightly parted','수줍은 미소':'a shy smile','장난스러움, 윙크':'playful, winking','밝은 웃음':'a bright smile','옅은 미소':'a faint smile','여유 있는 미소':'a relaxed smile','환한 웃음, 윙크':'a bright smile with a wink','다정한 미소':'an affectionate smile','서로 보며 웃음':'smiling at each other','벅찬 웃음':'an overjoyed smile','장난스러운 웃음':'a playful smile','눈 감고 웃음':'laughing with closed eyes','시큰둥함':'unimpressed','추위, 담담함':'feeling the cold, calm','수줍음':'shy','추위, 놀란 듯함':'feeling the cold, a little surprised','고요함':'quiet and still','설레는 웃음':'an excited smile','아련함':'wistful and tender','윙크':'winking','신난 웃음':'an excited laugh','잔잔한 미소':'a quiet smile','활짝 웃음':'a wide smile','쑥스러움':'bashful','따뜻한 웃음':'a warm smile','생각에 잠김':'lost in thought','고민':'pondering','밝은 미소':'a bright smile','장난스러움 / 잠':'one playful, one asleep','놀란 듯 입 벌림':'surprised, lips parted','담담함':'calm and neutral','짓궂은 미소':'a teasing smile','기다림, 생각':'waiting, thoughtful','무심함':'indifferent','궁금함':'curious','감탄, 웃음':'amazed, smiling','경쾌한 웃음':'a cheerful smile','따뜻한 미소':'a warm smile','시원한 웃음':'a hearty smile','무표정':'neutral','멍함':'absent-minded','장난스러움':'playful','놀란 듯함':'slightly surprised','나른함':'languid','부드러움':'soft and gentle','놀란 듯 입을 오므림':'surprised, with rounded lips','느긋함':'easygoing','눈 감음, 평온함':'peaceful, eyes closed','쓸쓸함':'a little lonely','잔잔함':'tranquil','눈 감은 미소':'smiling with closed eyes','슬픔':'sad','편안한 미소':'a comfortable smile','환한 미소':'a radiant smile','흐뭇한 미소':'a pleased smile','자신감, 담담함':'confident and calm','차분한 미소':'a calm smile','몰입, 잔잔함':'absorbed and tranquil','친절한 웃음':'a kind smile','여유 있는 웃음':'a relaxed, open smile','위엄 있는 무표정':'dignified and neutral','윙크, 미소':'a wink with a smile','부드러운 웃음':'a soft, open smile','나른한 미소':'a languid smile','자신 있는 미소':'a confident smile','살짝 놀람':'slightly surprised','온화한 웃음':'a gentle, open smile','여유 있음':'at ease','위엄 있는 미소':'a dignified smile','나른한 여유':'languid and at ease','분노, 결연함':'fierce and determined','담담한 위엄':'calm dignity','우아한 미소':'an elegant smile','서늘한 미소':'a cool smile','담담한 미소':'a calm slight smile','신난 웃음, 윙크':'an excited smile with a wink','집중, 담담함':'focused and calm'}
SH=dict(full='full body in the frame, head to feet',knee_up='framed from the thighs up',waist_up='framed from the waist up',bust='close framing, head and shoulders')
HG=dict(eye_level='camera at eye level',low='low camera angle, looking slightly up',very_low='very low camera angle, looking up',high='high camera angle, looking down')
DR=dict(front='body facing the viewer',three_quarter_screen_left='body turned three-quarters toward the left of the picture',three_quarter_screen_right='body turned three-quarters toward the right of the picture',side_screen_left='body in profile toward the left of the picture',side_screen_right='body in profile toward the right of the picture',back_screen_left='seen from behind, turned toward the left of the picture',back_screen_right='seen from behind, turned toward the right of the picture')
GZ=dict(viewer='eyes on the viewer',screen_left='eyes toward the left of the picture',screen_right='eyes toward the right of the picture',down='eyes looking down',up='eyes looking up',closed='eyes closed')
RT={(2,3):'vertical 2:3',(1,1):'square 1:1',(3,2):'horizontal 3:2'}
def cname(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in(1,3,5)];H,L,S_=colorsys.rgb_to_hls(r,g,b);H*=360;c=max(r,g,b)-min(r,g,b)
    if L>.93:return 'white'
    if L<.1:return 'black'
    t='very dark ' if L<.22 else 'dark ' if L<.4 else 'pale ' if L>.75 else ''
    if c<.035:return t+'gray'
    n=next(n for m,n in((15,'red'),(42,'brown' if L<.5 or c<.35 else 'orange'),(65,'olive' if L<.5 else 'yellow'),(165,'green'),(195,'teal'),(250,'blue'),(290,'violet'),(335,'magenta' if c>.35 and L<.7 else 'pink'),(361,'red' if L<.6 else 'pink')) if H<m)
    if n=='brown' and L>.6:n,t='beige',''
    if n=='red' and L>.6:n,t='dusty pink',''
    if n in('yellow','orange') and L>.8:n,t='cream',''
    return t+n
def light(x):
    b,s=x['brightness']['value'],x['saturation']['value']
    return ('dark, moody lighting' if b<.38 else 'bright, airy lighting' if b>.75 else 'balanced soft lighting')+', '+('vivid colors' if s>.5 else 'muted, gentle colors' if s<.22 else 'natural, clear colors')
AN=re.compile(r',? ?seen from (a very low angle|a low angle|slightly above|above)(?! the)')
def face(x):
    o=[]
    for f in x['faces']:
        t='; '.join(r[2] for r in comment(f)[0]);o.append((f"The {COL[f['character']]} woman: {t}." if len(x['faces'])>1 else t[0].upper()+t[1:]+'.'))
    return ' '.join(o)
if __name__=='__main__':
    out=[]
    for x in LB:
        k=x['id'];po,ou,bg=S[k];c=x['camera'];ch=x['characters'];w,h=x['image_size'];rt=min(RT,key=lambda a:abs(a[0]/a[1]-w/h))
        hv=c['height']['value'];m=AN.search(po+' | '+bg);hg=HG[hv]
        if m and hv=='eye_level':hg={'a very low angle':HG['very_low'],'a low angle':HG['low'],'slightly above':'camera slightly above eye level','above':HG['high']}[m[1]]
        po,bg=[AN.sub('',t) for t in(po,bg)];cm=[SH[c['shot']['value']],hg]
        if len(ch)==1:
            cm+=[DR.get(c['body_direction']['value']),GZ.get(c['gaze']['value'])];p=x['people'][0];f=p['face_position']['value'];hh=round(p['frame_height_ratio']['value']*20)*5
            who=f"Character: an original fictional adult woman, 20 years old, with an adult face, a soft oval jaw and adult proportions of about 7 heads tall; {CH[ch[0]]}. She is alone in the picture."
            fr=f" The figure fills {'almost the full' if hh>=95 else f'about {hh}% of the'} picture height"+(f", with her face {'left of center' if f[0]<.4 else 'right of center' if f[0]>.6 else 'near the horizontal center'} in the {'upper' if f[1]<1/3 else 'middle' if f[1]<2/3 else 'lower'} part." if f else '.')
        else:
            who=f"Characters: {'two' if len(ch)==2 else 'three'} original fictional adult women, each 20 years old, with adult faces, soft oval jaws and adult proportions of about 7 heads tall. "+' '.join(f"The {COL[a]} woman has {CH[a]}." for a in ch);fr=''
        e=x['expression'];lv=e['intensity_percent'];pal=list(dict.fromkeys(cname(z['hex']) for z in x['palette']['value']))[:4]
        L=[f'Illustration, {RT[rt]}.',who,'Outfit: '+ou+'.','Pose: '+po+'.',f"Expression: {EX[e['value']]}; {'subtle' if lv<=30 else 'clear' if lv<=60 else 'strong'} intensity. {face(x)}",'Camera: '+', '.join(z for z in cm if z)+'.'+fr,'Background: '+bg+'.',f"Light and color: {light(x)}. Main colors: {', '.join(pal)}.",'Art style: polished modern anime illustration, thin delicate line art, smooth blended shading with soft gradients, fine hair strands with gentle highlights, detailed fabric texture.','Signs, screens, clothing and surfaces are plain and unmarked.']
        out.append(dict(key=k,ratio=RT[rt],prompt='\n'.join(L)))
    assert len(out)==len(S)==347
    with open(f'{P}/prompts.jsonl','w',encoding='utf-8') as f:
        for z in out:f.write(json.dumps(z,ensure_ascii=False)+'\n')
    print(len(out))
