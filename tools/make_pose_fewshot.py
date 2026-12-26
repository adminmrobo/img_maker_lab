# 그림 → 동작 구조도(S3) 예시 짝 만들기. python3 make_pose_fewshot.py <갤러리 저장소> <막대 인형 폴더> <출력 폴더>
import json,sys,os,math,shutil
from PIL import Image,ImageDraw
G,P,O=sys.argv[1:4]
C=dict(out='#8b98a5',T='#1f9d55',RA='#e0a100',LA='#e5484d',RL='#8b46c9',LL='#2458d6')
E=[(5,6,'T'),(11,12,'T'),(6,12,'T'),(5,11,'T'),(6,8,'RA'),(8,10,'RA'),(5,7,'LA'),(7,9,'LA'),(12,14,'RL'),(14,16,'RL'),(11,13,'LL'),(13,15,'LL')]
N=['nose','left_eye','right_eye','left_ear','right_ear','left_shoulder','right_shoulder','left_elbow','right_elbow','left_wrist','right_wrist','left_hip','right_hip','left_knee','right_knee','left_ankle','right_ankle']
META=json.load(open(os.path.join(os.path.dirname(__file__),'pose_fewshot_meta.json')))
COL={(5,6):(170,255,0),(11,12):(0,255,85),(6,12):(0,255,0),(5,11):(85,255,0),(6,8):(255,170,0),(8,10):(255,255,0),(5,7):(255,0,0),(7,9):(255,85,0),(12,14):(0,170,255),(14,16):(0,85,255),(11,13):(0,255,170),(13,15):(0,255,255),(0,6):(255,0,85),(0,5):(255,0,170)}
def read_stick(path):
    """서버 막대 인형 PNG에서 관절 좌표를 읽는다. 선 색으로 뼈를 찾고, 관절의 검은 점 중심에 맞춘다."""
    import numpy as np, scipy.ndimage as nd
    a=np.asarray(Image.open(path).convert('RGB')).astype(int);b=a.max(2)<60;l,n=nd.label(b)
    dots=[(c[1],c[0]) for c,z in zip(nd.center_of_mass(b,l,range(1,n+1)),nd.sum(b,l,range(1,n+1))) if z<260]
    ends={}
    for e,c in COL.items():
        y,x=np.nonzero((abs(a-np.array(c)).max(2))<3)
        if len(x)<12: continue
        P=np.stack([x,y],1).astype(float);m=P.mean(0);u=np.linalg.svd(P-m,full_matrices=False)[2][0];t=(P-m)@u
        pts=[]
        for v,sg in((t.min(),-1),(t.max(),1)):
            q=m+u*(v+sg*7);nr=min(dots,key=lambda z:math.dist(z,q));pts.append(tuple(nr) if math.dist(nr,q)<9 else tuple(q))
        ends[e]=pts
    # 두 뼈가 만나는 점으로 양 끝의 이름을 정한다
    best=None
    import itertools
    ks=list(ends);cost=0;K={}
    from functools import reduce
    order=[(5,6),(6,12),(5,11),(11,12),(6,8),(8,10),(5,7),(7,9),(12,14),(14,16),(11,13),(13,15),(0,6),(0,5)]
    res=[]
    for flip in(0,1):
        K={};err=0
        for e in order:
            if e not in ends: continue
            p=ends[e]
            if e==(5,6): p=p[::-1] if flip else p
            else:
                def c(pp): return sum(math.dist(K[j],pp[z]) for z,j in enumerate(e) if j in K)
                p=min((p,p[::-1]),key=c);err+=c(p)
            for z,j in enumerate(e): K.setdefault(j,p[z])
        res.append((err,K))
    err,K=min(res,key=lambda r:r[0])
    return {j:(K[j][0]/a.shape[1],K[j][1]/a.shape[0]) for j in K},err
def tilt(a,b):
    if a[0]>b[0]: a,b=b,a
    return round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1)
def ang(a,b,c):
    v=[(a[0]-b[0],a[1]-b[1]),(c[0]-b[0],c[1]-b[1])];n=math.hypot(*v[0])*math.hypot(*v[1])
    return round(math.degrees(math.acos(max(-1,min(1,(v[0][0]*v[1][0]+v[0][1]*v[1][1])/n)))))
os.makedirs(O,exist_ok=True);idx=[]
for i,(k,m) in enumerate(META.items(),1):
    K,err=read_stick(f'{P}/src_{k}.png');im=Image.open(f'{G}/img/full/src_{k}.webp').convert('RGB')
    ok=[n in K and n not in m.get('hidden',[]) for n in range(17)];q=[(K[n][0]*im.width,K[n][1]*im.height) if n in K else (0,0) for n in range(17)]
    S=2;W=Image.new('RGB',(im.width*S,im.height*S),'white');g=ImageDraw.Draw(W)
    def L(a,b,c,w=7): g.line([q[a][0]*S,q[a][1]*S,q[b][0]*S,q[b][1]*S],fill=C[c],width=w*S)
    sh=((q[5][0]+q[6][0])/2,(q[5][1]+q[6][1])/2)
    r=max(math.dist(sh,q[0])*.62,26);cx,cy=q[0][0],q[0][1]-r*.25
    g.ellipse([(cx-r*.8)*S,(cy-r)*S,(cx+r*.8)*S,(cy+r)*S],outline=C['out'],width=4*S)
    for a,b,c in E:
        if ok[a] and ok[b]: L(a,b,c)
    for n in range(5,17):
        if ok[n]: c='LA' if n in(5,7,9) else 'RA' if n in(6,8,10) else 'LL' if n in(11,13,15) else 'RL';g.ellipse([(q[n][0]-8)*S,(q[n][1]-8)*S,(q[n][0]+8)*S,(q[n][1]+8)*S],fill=C[c],outline='white',width=2*S)
    f=f'{O}/{i:02d}_{k}';os.makedirs(f,exist_ok=True)
    W.resize(im.size,Image.LANCZOS).save(f+'/s3_motion.png');im.save(f+'/image.webp',quality=88)
    A={}
    for nm,(a,b,c) in dict(right_elbow=(6,8,10),left_elbow=(5,7,9),right_knee=(12,14,16),left_knee=(11,13,15)).items():
        if ok[a] and ok[b] and ok[c]: A[nm]=ang(q[a],q[b],q[c])
    lab=dict(id=f'fewshot_{k}',source_image=f'fruitfly-lab-gpt-image-gallery/img/full/src_{k}.webp',image_size=list(im.size),coordinate='normalized_top_left',motion=dict(
        joints_coco17=dict(source='auto (로컬 서버 막대 인형에서 읽음)',value=[dict(name=N[n],xy=[round(q[n][0]/im.width,4),round(q[n][1]/im.height,4)] if ok[n] else None,visible=ok[n]) for n in range(17)]),
        shoulder_tilt_deg=dict(source='computed',value=tilt(q[5],q[6])),hip_tilt_deg=dict(source='computed',value=tilt(q[11],q[12]) if ok[11] and ok[12] else None),
        joint_angles_deg=dict(source='computed (화면 위 2차원 각도)',value=A),action=dict(source='manual',value=m['action']),hands=dict(right=dict(source='manual',value=m['right']),left=dict(source='manual',value=m['left']))),teaches=m['teaches'])
    json.dump(lab,open(f+'/labels.json','w'),ensure_ascii=False,indent=1);idx.append((k,round(err,1),sum(ok)))
print(idx)
