"""애니메이션 얼굴의 28점과 눈동자를 뽑는다. 가중치: https://github.com/hysts/anime-face-detector/releases (mmpose_anime-face_hrnetv2.pth)
0~4 얼굴선, 5~7·8~10 눈썹, 11~16·17~22 눈(위 셋, 아래 셋), 23 코, 24~27 입(왼쪽, 위, 오른쪽, 아래)"""
import os,torch,timm,numpy as np,cv2,json,math
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
s=torch.load(os.environ.get('ANIME_FACE_PTH','mmpose_anime-face_hrnetv2.pth'),map_location='cpu',weights_only=True);s=s.get('state_dict',s)
M=timm.create_model('hrnet_w18',pretrained=False);M.load_state_dict({a[9:]:v for a,v in s.items() if a.startswith('backbone.')},strict=False);M.eval()
H=torch.nn.Sequential(torch.nn.Conv2d(270,270,1),torch.nn.BatchNorm2d(270),torch.nn.ReLU(),torch.nn.Conv2d(270,28,1));H.load_state_dict({a.split('final_layer.')[1]:v for a,v in s.items() if a.startswith('keypoint_head.final')});H.eval()
mu,sd=np.array([.485,.456,.406],'f4'),np.array([.229,.224,.225],'f4')
def net(x):
    x=M.act1(M.bn1(M.conv1(x)));x=M.act2(M.bn2(M.conv2(x)));y=M.stages(x)
    return H(torch.cat([y[0]]+[torch.nn.functional.interpolate(z,size=y[0].shape[2:],mode='bilinear',align_corners=False) for z in y[1:]],1))
def once(im,cx,cy,sz):
    k=sz/256;A=np.array([[k,0,cx-sz/2],[0,k,cy-sz/2]],'f4');c=cv2.warpAffine(im,A,(256,256),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
    t=torch.from_numpy(((c/255-mu)/sd).transpose(2,0,1).astype('f4'))
    with torch.no_grad():h=net(torch.stack([t]))[0].numpy()
    o=[]
    for m in h:
        y,x=divmod(int(m.argmax()),64);v=float(m.max());dx=dy=0
        if 0<x<63:dx=.25*np.sign(m[y,x+1]-m[y,x-1])
        if 0<y<63:dy=.25*np.sign(m[y+1,x]-m[y-1,x])
        o.append([(x+dx)*4*k+cx-sz/2,(y+dy)*4*k+cy-sz/2,v])
    return np.array(o)
def start(p,W,Hh):
    q=[(z['xy'][0]*W,z['xy'][1]*Hh) if z['xy'] else None for z in p['joints_coco17']['value']]
    f=[a for a in q[:3] if a];d=[]
    if q[1] and q[2]:d.append(math.dist(q[1],q[2])*2.6)
    if q[5] and q[6] and f:
        n=((q[5][0]+q[6][0])/2,(q[5][1]+q[6][1])/2);d.append(math.dist(n,np.mean(f,0))*1.25)
    if not f or not d:return None
    c=np.mean(f,0);return c[0],c[1],max(d)
def face(im,p):
    h,w=im.shape[:2];b=start(p,w,h)
    if not b:return None
    cx,cy,sz=b;L=once(im,cx,cy,sz*1.3)
    for _ in range(2):
        a,z=L[:,:2].min(0),L[:,:2].max(0);cx,cy=(a+z)/2;sz=max(z-a)*1.45;L=once(im,cx,cy,sz)
    return L
load=lambda x:np.asarray(Image.open(R+x['image']).convert('RGB'))
LB={x['id']:x for x in map(json.loads,open(R+'labels/original/2026-12-27/all.jsonl'))}
def fit(E,k=1.12):m=E.mean(0);return m+(E-m)*k
def iris(im,E):
    """눈 다각형 안에서 흰자보다 어두운 원을 찾는다. 돌려주는 값: x,y,r,대비"""
    F=fit(E)[[0,1,2,5,4,3]];w=np.linalg.norm(E[2]-E[0]);w=max(w,np.linalg.norm(E[5]-E[3]))
    sc=max(1,80/w);x0,y0=F.min(0)-3;x1,y1=F.max(0)+3;W,H=int((x1-x0)*sc)+1,int((y1-y0)*sc)+1
    A=np.array([[1/sc,0,x0],[0,1/sc,y0]],'f4');c=cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP).astype('f4').min(2)
    G=(F-[x0,y0])*sc;m=np.zeros((H,W),'u1');cv2.fillPoly(m,[np.int32(G.round())],1);m=m>0
    if m.sum()<60:return None
    hi=np.percentile(c[m],92);D=np.clip((hi-c)/max(hi-np.percentile(c[m],8),25),0,1)
    e=(E[2]-E[0])+(E[5]-E[3]);e=e/np.linalg.norm(e);n=np.array([-e[1],e[0]]);ce=(E.mean(0)-[x0,y0])*sc;ww=w*sc;Y,X=np.mgrid[:H,:W];best=None
    hh=np.ptp((G-ce)@n)
    for r in np.arange(.19,(.35 if hh/ww>.62 else .27),.02)*ww:
        for t in np.arange(-.26,.27,.03)*ww:
            for s in(-.08*ww,-.02*ww,.04*ww):
                q=ce+e*t+n*s;d=np.hypot(X-q[0],Y-q[1]);a=m&(d<r);b=m&(d>=r*1.12)
                if a.sum()<30 or b.sum()<25:continue
                v=D[a].mean()-D[b].mean()+.12*r/ww-.25*abs(t)/ww
                if best is None or v>best[0]:best=(v,q,r)
    if not best:return None
    q=best[1]/sc+[x0,y0];return float(q[0]),float(q[1]),float(best[2]/sc),float(best[0])
def op(E,roll):
    c,s=math.cos(-roll),math.sin(-roll);q=np.array([[x*c-y*s,x*s+y*c] for x,y in E]);z=np.ptp(q,0);return z[1]/z[0]

if __name__=='__main__':
    out={}
    for k,x in LB.items():
        im=load(x);out[k]=[]
        for p in x['people']:
            L=face(im,p)
            if L is None:out[k].append(None);continue
            P=L[:,:2];out[k].append(dict(points=L.round(3).tolist(),iris=[iris(im,E) for E in(P[11:17],P[17:23])]))
    json.dump(out,open('face_points.json','w'))
