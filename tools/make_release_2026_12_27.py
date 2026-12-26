"""원본 347장의 라벨·구조도·프롬프트 파일을 만든다.
입력(저장소 밖): 관절점 원자료, 눈으로 적은 장면 라벨, 실행한 jobs.json. 경로는 --work, --packs 로 준다."""
import json,csv,os,glob,re,argparse,math
from PIL import Image,ImageDraw
import numpy as np
A=argparse.ArgumentParser();A.add_argument('--work',required=True);A.add_argument('--packs',required=True);A.add_argument('--final',required=True);a=A.parse_args()
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));DAY='2026-12-27';O=f'{ROOT}/originals/{DAY}/'
KO=dict(haru='하루',sia='시아',moa='모아',teacher='작화선생')
SHOT=dict(F=('full','전신'),K=('knee_up','무릎·허벅지 위'),W=('waist_up','허리 위'),B=('bust','가슴 위'))
HGT=dict(E=('eye_level','눈높이'),L=('low','낮음(올려다봄)'),LL=('very_low','아주 낮음'),U=('high','높음(내려다봄)'))
DIR=dict(F=('front','정면'),QL=('three_quarter_screen_left','화면 왼쪽으로 비스듬히'),QR=('three_quarter_screen_right','화면 오른쪽으로 비스듬히'),SL=('side_screen_left','옆모습, 화면 왼쪽'),SR=('side_screen_right','옆모습, 화면 오른쪽'),BL=('back_screen_left','뒤쪽에서, 화면 왼쪽을 봄'),BR=('back_screen_right','뒤쪽에서, 화면 오른쪽을 봄'),X=('mixed','사람마다 다름'))
GAZE=dict(V=('viewer','보는 사람'),D=('down','아래'),U=('up','위'),L=('screen_left','화면 왼쪽'),R=('screen_right','화면 오른쪽'),C=('closed','눈 감음'),X=('mixed','사람마다 다름'))
J17='nose left_eye right_eye left_ear right_ear left_shoulder right_shoulder left_elbow right_elbow left_wrist right_wrist left_hip right_hip left_knee right_knee left_ankle right_ankle'.split()
SFIX=dict(o050_haru='K',o200_haru='K',o092_sia='K')
# 겹쳐 확인하며 비운 관절(가려지거나 다른 팔다리로 잘못 잡힌 것)
DROP={'o043_haru':[8,10],'o317_moa':[8,10],'o247_haru':[8,10],'new_25_moa':[11,12]}
REVIEW={'o043_haru':'오른팔을 잘못 잡아 비움','o317_moa':'한 팔이 두 번 잡혀 한쪽을 비움','o247_haru':'포갠 팔을 잘못 잡아 비움','new_25_moa':'골반이 한 점으로 겹쳐 비움','o073_haru_moa':'누운 하루의 관절은 이불에 가려 잡지 못함','o278_teacher':'팔짱 낀 팔의 좌우가 불확실함','o264_haru':'우산 든 팔의 좌우가 불확실함','o081_teacher':'돌아선 몸의 팔 좌우가 불확실함'}
C=dict(ra='#e0a800',la='#e23b3b',rl='#8a4fd0',ll='#2b62e0',t='#17a35a',cy='#1aa6a6',g='#8b94a0',m='#d23bb0')
BONE=[(6,8,'ra'),(8,10,'ra'),(5,7,'la'),(7,9,'la'),(12,14,'rl'),(14,16,'rl'),(11,13,'ll'),(13,15,'ll'),(5,11,'t'),(6,12,'t'),(5,6,'t'),(11,12,'t')]
def V(v,s):return dict(value=v,source=s)
def ang(p,q,r):
    u=(p[0]-q[0],(p[1]-q[1])*1.5);w=(r[0]-q[0],(r[1]-q[1])*1.5);n=math.hypot(*u)*math.hypot(*w)
    return round(math.degrees(math.acos(max(-1,min(1,(u[0]*w[0]+u[1]*w[1])/n))))) if n else None
def tilt(l,r):
    if not l or not r:return None
    p,q=sorted((l,r));return round(math.degrees(math.atan2(-(q[1]-p[1])*1.5,q[0]-p[0])),1)
def palette(im):
    s=im.convert('RGB').resize((96,144)).quantize(5,method=Image.Quantize.MEDIANCUT);p=s.getpalette();n=sorted(s.getcolors(),reverse=True);t=sum(c for c,_ in n)
    h=np.asarray(im.convert('HSV').resize((96,144)),float)
    return [dict(hex='#%02x%02x%02x'%tuple(p[i*3:i*3+3]),ratio=round(c/t,3)) for c,i in n],round(h[...,2].mean()/255,3),round(h[...,1].mean()/255,3)
R=json.load(open(a.work+'/pose_raw.json'));L={}
for f in ('lab1','lab2','lab3','labn'):
    for l in open(f'{a.work}/{f}.txt',encoding='utf-8'):
        p=l.rstrip('\n').split('|');L[('n' if f=='labn' else '')+(p[0] if p[0][0]=='S' or f=='labn' else p[0].zfill(3))]=p[1:]
JB={}
for n in range(1,6):
    for j in json.load(open(glob.glob(f'{a.packs}/samplepack/이미지_제작_{n}_*장')[0]+'/jobs.json')):JB[j['key']]=(f'set_{n}',j)
NP=f'{a.packs}/newpack/새_장면_37장'
for j in json.load(open(NP+'/jobs.json')):JB[j['key']]=('new',j)
ED={j['key']:j for j in json.load(open(f'{a.packs}/redo/다시_만들기_13장/jobs.json'))}
FX={r['파일'][:-4]:r['고친 내용'] for r in csv.DictReader(open(a.final,encoding='utf-8-sig'))}
def pubref(r):return 'unpublished_sample' if r.startswith('samples/') else r.replace('pose/','pose_guide/')
for d in (f'labels/original/{DAY}',f'structure/{DAY}',f'prompts/original/{DAY}/pose_guide'):os.makedirs(f'{ROOT}/{d}',exist_ok=True)
rows=[];PR=[];ALL=[]
for k in sorted(R):
    new=k[0]=='n';i='n'+k[4:6] if new else k.split('_')[0][1:];s=list(L[i]);s[0]=SFIX.get(k,s[0]);ch=[c for c in k.split('_') if c in KO];st,j=JB[k]
    im=Image.open(O+k+'.webp');pal,br,sa=palette(im);ppl=[];P=R[k]
    if k=='o073_haru_moa':P=[P[1] if P[1]['conf']>P[0]['conf'] else P[0]];who=['moa']
    else:who=ch if len(P)==len(ch) else ch[:len(P)]
    if k=='o061_haru_moa' or len(P)>1: P=sorted(P,key=lambda t:t['kp'][0][0])
    for c,p in zip(who,P):
        q=[];
        for n,(x,y,cf,dv) in enumerate(p['kp']):
            ok=cf>.4 and dv<=.05 and 0<=x<=1 and 0<=y<=1 and n not in DROP.get(k,[]);q.append((round(x,4),round(y,4)) if ok else None)
        g=lambda *t:ang(*[q[z] for z in t]) if all(q[z] for z in t) else None
        b=[round(max(0,min(1,v)),4) for v in p['box']]
        ppl.append(dict(character=c,name_ko=KO[c],box=V(b,'auto'),joints_coco17=dict(source='auto',value=[dict(name=nm,xy=list(z) if z else None,confidence=round(p['kp'][n][2],3) if z else None,visible=bool(z)) for n,(nm,z) in enumerate(zip(J17,q))]),
          joint_angles_deg=V({n:v for n,v in dict(right_elbow=g(6,8,10),left_elbow=g(5,7,9),right_knee=g(12,14,16),left_knee=g(11,13,15)).items() if v is not None},'computed'),
          shoulder_tilt_deg=V(tilt(q[5],q[6]),'computed'),hip_tilt_deg=V(tilt(q[11],q[12]),'computed'),
          face_position=V(list(q[0]) if q[0] else None,'auto'),frame_height_ratio=V(round(b[3]-b[1],3),'computed'),frame_width_ratio=V(round(b[2]-b[0],3),'computed')))
    src='design' if new else 'manual'
    T=dict(action=j.get('title'),background=j.get('background_ko'),outfit=j.get('outfit_ko'),expression=j.get('expression_ko'),pct=int(j.get('expression_pct',0))) if new else dict(zip(('action','background','outfit','expression'),s[4:8]),pct=int(s[8]))
    cam=lambda D,z:dict(value=D[z][0],ko=D[z][1],source='manual')
    lb=dict(schema_version='0.2',id=k,image=f'originals/{DAY}/{k}.webp',image_size=list(im.size),coordinate='normalized_top_left',characters=ch,ref_age=V(20,'design'),
      camera=dict(shot=cam(SHOT,s[0]),height=cam(HGT,s[1]),body_direction=cam(DIR,s[2]),gaze=cam(GAZE,s[3])),people=ppl,
      action=V(T['action'],src),background=V(T['background'],src),outfit=V(T['outfit'],src),expression=dict(value=T['expression'],intensity_percent=T['pct'],source=src),
      palette=V(pal,'auto'),brightness=V(br,'auto'),saturation=V(sa,'auto'),
      production=dict(tool='ChatGPT image generation (detailed model name not shown)',group=st,edit_after=FX.get(k) or None),review_note=REVIEW.get(k))
    json.dump(lb,open(f'{ROOT}/labels/original/{DAY}/{k}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);ALL.append(lb)
    # --- 구조도 두 겹
    W,H=512,768;D=f'{ROOT}/structure/{DAY}/{k}';os.makedirs(D,exist_ok=True)
    m=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(m);c2=Image.new('RGB',(W,H),'white');e=ImageDraw.Draw(c2)
    for t in (1/3,2/3):e.line((W*t,0,W*t,H),fill='#c9d6d6',width=2);e.line((0,H*t,W,H*t),fill='#c9d6d6',width=2)
    e.rectangle((2,2,W-3,H-3),outline=C['cy'],width=4)
    for p in ppl:
        q=[(z['xy'][0]*W,z['xy'][1]*H) if z['xy'] else None for z in p['joints_coco17']['value']]
        sh=((q[5][0]+q[6][0])/2,(q[5][1]+q[6][1])/2) if q[5] and q[6] else None;hp=((q[11][0]+q[12][0])/2,(q[11][1]+q[12][1])/2) if q[11] and q[12] else None
        if q[0]:
            r=max(math.dist(q[0],sh)*.62 if sh else 0,W*.05);r=min(r,W*.24);cx,cy=q[0][0],q[0][1]-r*.35
            d.ellipse((cx-r*.8,cy-r,cx+r*.8,cy+r),outline=C['g'],width=5);e.ellipse((cx-r*.8,cy-r,cx+r*.8,cy+r),outline=C['g'],width=4);d.ellipse((q[0][0]-4,q[0][1]-4,q[0][0]+4,q[0][1]+4),fill=C['g'])
            if sh:d.line((cx,cy+r,*sh),fill=C['g'],width=5)
        for x,y,z in BONE:
            if q[x] and q[y]:d.line((*q[x],*q[y]),fill=C[z],width=8)
        if q[0] and sh and hp:
            end=[z for z in (q[15],q[16]) if z];pts=[q[0],sh,hp]+([(sum(z[0] for z in end)/len(end),sum(z[1] for z in end)/len(end))] if end else []);d.line(pts,fill=C['m'],width=3,joint='curve')
        for z in q[5:]:
            if z:d.ellipse((z[0]-6,z[1]-6,z[0]+6,z[1]+6),fill='white',outline='#333',width=2)
        b=p['box']['value'];e.rectangle((b[0]*W,b[1]*H,b[2]*W,b[3]*H),outline=C['t'],width=4)
        if q[0]:e.line((q[0][0]-9,q[0][1],q[0][0]+9,q[0][1]),fill=C['la'],width=3);e.line((q[0][0],q[0][1]-9,q[0][0],q[0][1]+9),fill=C['la'],width=3)
    m.quantize(32).save(D+'/s3_motion.png');c2.quantize(16).save(D+'/s4_composition.png')
    # --- 프롬프트
    steps=[]
    if k in ED and ED[k]['type']=='new':steps.append(dict(step='generate',prompt=ED[k]['prompt'],references=[pubref(r) for r in ED[k]['refs']]))
    else:
        steps.append(dict(step='generate',prompt=j['prompt'],references=[pubref(r) for r in j['refs']]))
        if k in ED:steps.append(dict(step='edit',prompt=ED[k]['prompt'],references=['result of the previous step']))
        elif FX.get(k):steps.append(dict(step='post_process',note=FX[k]))
    PR.append(dict(key=k,ratio=j.get('ratio','vertical 2:3'),steps=steps))
    if new:Image.open(f'{NP}/{j["refs"][0]}').save(f'{ROOT}/prompts/original/{DAY}/pose_guide/{k}.png')
    rows.append([k,'·'.join(KO[c] for c in ch),SHOT[s[0]][1],HGT[s[1]][1],DIR[s[2]][1],GAZE[s[3]][1],T['action'],T['background'],T['outfit'],T['expression'],T['pct'],FX.get(k,''),REVIEW.get(k,'')])
with open(f'{ROOT}/labels/original/{DAY}/index.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('파일,인물,샷,카메라 높이,몸 방향,시선,동작,배경,의상,표정,표정 세기(%),고친 내용,확인할 점'.split(','));w.writerows(rows)
with open(f'{ROOT}/labels/original/{DAY}/all.jsonl','w',encoding='utf-8') as f:
    for x in ALL:f.write(json.dumps(x,ensure_ascii=False)+'\n')
with open(f'{ROOT}/prompts/original/{DAY}/prompts.jsonl','w',encoding='utf-8') as f:
    for x in PR:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print(len(ALL),sum(len(x['people']) for x in ALL),sum(z['visible'] for x in ALL for p in x['people'] for z in p['joints_coco17']['value']))
