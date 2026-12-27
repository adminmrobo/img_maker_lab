"""라벨과 프롬프트로 웹페이지(index.html, src/*.html)를 만든다. 저장소 맨 위에서 python tools/make_site.py"""
import json,os,html,math,re
from PIL import Image
import numpy as np
from face_text import comment,values,svg,frame
DAY='2026-12-27';R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
LB=[json.loads(l) for l in open(f'labels/original/{DAY}/all.jsonl',encoding='utf-8')];PR={}
for l in open(f'prompts/original/{DAY}/prompts.jsonl',encoding='utf-8'):x=json.loads(l);PR[x['key']]=x
LB.sort(key=lambda x:(x['id'][0]=='n',x['id'].startswith('oS'),x['id']))
KO=dict(haru='하루',sia='시아',moa='모아',teacher='작화선생');E=lambda s:html.escape(str(s if s is not None else ''))
HAIR=dict(haru='분홍 긴 머리, 앞머리 가운데 남색 줄, 정수리 번 2개, 파란 눈',sia='긴 흑발 생머리, 회색 눈, 은색 물방울 귀걸이',moa='애시 베이지 긴 웨이브 머리, 호박색 눈, 왼쪽 귀 위 흰 리본',teacher='짙은 남색 단발, 회색 눈')
C=dict(ra='#e0a800',la='#e23b3b',rl='#8a4fd0',ll='#2b62e0',t='#17a35a')
BONE=[(6,8,'ra'),(8,10,'ra'),(5,7,'la'),(7,9,'la'),(12,14,'rl'),(14,16,'rl'),(11,13,'ll'),(13,15,'ll'),(5,11,'t'),(6,12,'t'),(5,6,'t'),(11,12,'t')]
def skel(x):
    s=''
    for p in x['people']:
        q=[(z['xy'][0]*200,z['xy'][1]*300) if z['xy'] else None for z in p['joints_coco17']['value']]
        if q[0] and q[5] and q[6]:
            m=((q[5][0]+q[6][0])/2,(q[5][1]+q[6][1])/2);r=max(9,min(47,math.dist(q[0],m)*.62));s+=f'<ellipse cx="{q[0][0]:.1f}" cy="{q[0][1]-r*.35:.1f}" rx="{r*.8:.1f}" ry="{r:.1f}" fill="none" stroke="#8b94a0" stroke-width="2.5"/>'
        for a,b,c in BONE:
            if q[a] and q[b]:s+=f'<line x1="{q[a][0]:.1f}" y1="{q[a][1]:.1f}" x2="{q[b][0]:.1f}" y2="{q[b][1]:.1f}" stroke="{C[c]}" stroke-width="3.6" stroke-linecap="round"/>'
        for z in q[5:]:
            if z:s+=f'<circle cx="{z[0]:.1f}" cy="{z[1]:.1f}" r="2.4" fill="#fff" stroke="#333" stroke-width="1"/>'
    return s
def comp(x):
    s=''.join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="#1971c2" stroke-dasharray="4 4"/>' for a,b,c,d in ((66.7,0,66.7,300),(133.3,0,133.3,300),(0,100,200,100),(0,200,200,200)))
    for p in x['people']:
        b=p['box']['value'];f=p['face_position']['value'];s+=f'<rect x="{b[0]*200:.1f}" y="{b[1]*300:.1f}" width="{(b[2]-b[0])*200:.1f}" height="{(b[3]-b[1])*300:.1f}" fill="none" stroke="#d9480f" stroke-width="2.5"/>'
        if f:s+=f'<circle cx="{f[0]*200:.1f}" cy="{f[1]*300:.1f}" r="9" fill="none" stroke="#d9480f" stroke-width="2.5"/>'
    return s
def cam(x):
    c=x['camera'];d={'front':0,'three_quarter_screen_left':-40,'three_quarter_screen_right':40,'side_screen_left':-90,'side_screen_right':90,'back_screen_left':-140,'back_screen_right':140}.get(c['body_direction']['value']);h={'eye_level':0,'low':22,'very_low':38,'high':-26}[c['height']['value']]
    a='<text x="82" y="14" class="t">위에서 본 모습</text><text x="248" y="14" class="t">옆에서 본 모습</text><circle cx="82" cy="78" r="13" fill="#1971c2"/>'
    if d is not None:
        t=math.radians(d);X,Y=82+34*math.sin(t),78+34*math.cos(t);a+=f'<line x1="82" y1="78" x2="{X:.1f}" y2="{Y:.1f}" stroke="#1971c2" stroke-width="4"/><circle cx="{X:.1f}" cy="{Y:.1f}" r="4.5" fill="#1971c2"/>'
    a+='<rect x="72" y="134" width="20" height="13" rx="2" fill="#d9480f"/><path d="M82 134L58 112M82 134L106 112" stroke="#d9480f" stroke-dasharray="3 3"/>'
    y=52+h*1.5;a+=f'<circle cx="290" cy="52" r="9" fill="#1971c2"/><rect x="284" y="62" width="12" height="74" rx="4" fill="#1971c2"/><line x1="205" y1="137" x2="325" y2="137" stroke="#bbb"/><rect x="205" y="{y:.0f}" width="20" height="13" rx="2" fill="#d9480f"/><line x1="226" y1="{y+6:.0f}" x2="282" y2="{58 if h==0 else 78}" stroke="#d9480f" stroke-width="2"/>'
    return f'<svg viewBox="0 0 340 152" role="img" aria-label="카메라 위치">{a}</svg>'
LINE=[('Illustration','형식'),('Character','인물'),('Outfit','의상'),('Pose:','포즈'),('Expression','표정'),('Camera','카메라'),('Background','배경'),('Light','빛과 색'),('Art style','화풍'),('Signs','글자 막기')]
def split(p):
    o=''
    for l in p.split('\n'):
        if l.strip():o+=f'<div class="pl"><span>{next((k for a,k in LINE if l.startswith(a)),"지시")}</span><code>{E(l)}</code></div>'
    return o
CSS=''':root{--ac:#d9480f;--ac2:#1971c2;--fg:#1d1b20;--mute:#6b6670;--line:#e4e1dd;--soft:#fff4e6;--mono:"JetBrains Mono",ui-monospace,monospace}
*{box-sizing:border-box}[hidden]{display:none!important}body{margin:0;background:#fff;color:var(--fg);font:15px/1.6 "IBM Plex Sans KR",system-ui,sans-serif;word-break:keep-all;overflow-wrap:anywhere}
a{color:var(--ac2)}.w{max-width:1280px;margin:0 auto;padding:0 24px}header{background:var(--soft);border-bottom:3px solid var(--ac);padding:28px 0 22px}h1{font-size:29px;line-height:1.3;margin:10px 0 8px}.m{color:var(--mute)}.s{font-size:13px}p{margin:8px 0}
.pill{display:inline-block;background:#fff;border:1px solid var(--line);border-radius:99px;padding:4px 13px;font-size:13px;margin:4px 6px 0 0}footer{border-top:1px solid var(--line);margin-top:36px;padding:20px 0 40px;font-size:13px;color:var(--mute)}
button,select,input{font:inherit}button{cursor:pointer}button:focus-visible,a:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #74b0e8;outline-offset:2px}'''
HEAD=lambda t,d,extra,og:f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(t)}</title><meta name="description" content="{E(d)}"><meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(d)}"><meta property="og:image" content="https://adminmrobo.github.io/img_maker_lab/{og}"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet"><style>{CSS}{extra}</style></head><body>'
FOOT='<footer><div class="w"><p>이미지는 모두 AI로 만들었고, 등장인물은 가상의 20세 이상 성인입니다.</p><p><b>이용 조건</b> 이미지 <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.ko">CC BY-NC 4.0</a>(출처 표시, 비상업) · 라벨·구조도·프롬프트·문서 <a href="https://creativecommons.org/licenses/by/4.0/deed.ko">CC BY 4.0</a>(출처 표시) · 코드 <a href="https://github.com/adminmrobo/img_maker_lab/blob/main/LICENSE-CODE">MIT</a>. 이미지는 GPT로 만들었으므로 OpenAI 약관에 따라 OpenAI와 경쟁하는 모델을 개발하는 데 쓸 수 없습니다. 캐릭터의 이름과 상표 권리는 허락하지 않습니다.</p><p>글 · 안상선 ((주)M-Robo 대표) · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">저자 소개</a> · <a href="https://github.com/adminmrobo/img_maker_lab">GitHub 저장소</a></p></div></footer>'
SC='''.top{display:grid;grid-template-columns:minmax(280px,440px) 1fr;gap:26px;margin-top:24px;align-items:start}.fig{position:sticky;top:14px;margin:0}.fig .im{position:relative;border:1px solid var(--line);border-radius:12px;overflow:hidden}.fig img{display:block;width:100%;height:auto;aspect-ratio:2/3}.fig svg{position:absolute;inset:0;width:100%;height:100%}.bt{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}.bt button,.bt a,.cp{border:1px solid var(--line);background:#fff;border-radius:99px;padding:7px 14px;font-size:13px;color:var(--fg);text-decoration:none}.bt button[aria-pressed=true]{background:var(--fg);color:#fff}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(255px,1fr));gap:14px}.c{border:1px solid var(--line);border-radius:12px;padding:15px 17px}.c h2{font-size:17px;margin:0 0 8px;display:flex;gap:7px;align-items:baseline}.c h2 i{font-style:normal;color:var(--ac)}.c h2 em{margin-left:auto;font:500 11px "IBM Plex Sans KR";background:#e7f5ff;color:#1864ab;border-radius:5px;padding:2px 7px;white-space:nowrap}.c svg.k{display:block;margin:0 auto 8px;height:225px;border:1px solid #ccc}.wide{grid-column:1/-1}.t{font-size:10.5px;text-anchor:middle;fill:#555}
.b{display:grid;grid-template-columns:92px 1fr 54px;gap:8px;align-items:center;font-size:13px;margin:5px 0}.b u{height:7px;background:#eee;border-radius:9px;overflow:hidden}.b u b{display:block;height:100%;background:var(--ac)}.sw{display:flex;height:34px;border-radius:7px;overflow:hidden;border:1px solid var(--line)}.sl{display:flex;flex-wrap:wrap;gap:4px 14px;font:12px var(--mono);margin:8px 0}
.pr{border:2px solid var(--ac);border-radius:14px;padding:18px 20px;margin-top:26px}.pr h2{margin:0 0 4px;font-size:20px}.pr h3{font-size:15px;margin:18px 0 6px}.pl{display:grid;grid-template-columns:140px 1fr;gap:12px;padding:8px 0;border-top:1px solid var(--line)}.pl span{font-size:13px;font-weight:500;color:var(--ac)}.pl code{font:13px/1.6 var(--mono);white-space:pre-wrap}.nt{background:#fff9db;border-left:4px solid #f59f00;padding:8px 13px;border-radius:5px;font-size:14px}.pg{width:96px;border:1px solid var(--line);border-radius:7px;margin:6px 6px 0 0}
.f3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:10px 0}.f3 figure{margin:0}.f3 svg{display:block;width:100%;border:1px solid var(--line);border-radius:9px}.f3 figcaption{font-size:12px;text-align:center;color:var(--mute);margin-top:3px}.f2{display:grid;grid-template-columns:1fr 1.4fr;gap:22px}.f2 h3,.fn{font-size:15px;margin:10px 0 4px}.fn{border-top:2px solid var(--line);padding-top:12px;margin-top:16px}.fs{font-size:16px}.fr{display:flex;justify-content:space-between;gap:10px;border-top:1px solid var(--line);padding:6px 0;margin:0;font-size:13.5px}.fc{border-top:1px solid var(--line);padding:6px 0;font-size:14px}.fc b{color:var(--ac);margin-right:8px}.fc code{display:block;font:12px/1.5 var(--mono);color:var(--mute)}
@media(max-width:560px){.f2{grid-template-columns:1fr;gap:0}.f3{gap:5px}}
@media(max-width:820px){.top{grid-template-columns:1fr}.fig{position:static;max-width:440px;margin:auto}.pl{grid-template-columns:1fr;gap:2px}.w{padding:0 16px}h1{font-size:24px}}'''
os.makedirs('src',exist_ok=True);os.makedirs('assets/thumb',exist_ok=True);open('.nojekyll','w').close()
bar=lambda n,v,t:f'<div class="b"><span>{n}</span><u><b style="width:{min(100,max(0,v)):.0f}%"></b></u><span>{t}</span></div>'
src=lambda s:{'manual':'그림을 보고 적음','design':'미리 정한 값','auto':'도구로 뽑음','computed':'좌표로 계산'}[s]
def face_html(x):
    W,H=x['image_size'];e=x['expression'];lv=e['intensity_percent'];o=''
    for i,f in enumerate(x['faces']):
        R,su=comment(f);X,Y,S=frame(f,W,H);u=S/150;vb=f'{X:.0f} {Y:.0f} {S:.0f} {S:.0f}';g=svg(f,W,H,u,f'fc{i}');bg=f'<rect x="{X:.0f}" y="{Y:.0f}" width="{S:.0f}" height="{S:.0f}" fill="#fff"/>'
        im=lambda q:f'<image href="../{x["image"]}" width="{W}" height="{H}" opacity="{q}"/>'
        fg=''.join(f'<figure><svg viewBox="{vb}" role="img" aria-label="{t}">{bg}{z}</svg><figcaption>{t}</figcaption></figure>' for t,z in (('완성 그림',im(1)),('구조만',g),('겹쳐 보기',im(.5)+g.replace(f'fc{i}',f'fd{i}'))))
        nm=f'<h3 class="fn">{KO[f["character"]]}</h3>' if len(x['faces'])>1 else ''
        o+=f'{nm}<p class="fs">{E(su)}</p><div class="f3">{fg}</div><div class="f2"><div><h3>그림에서 잰 값</h3>'+''.join(f'<p class="fr"><span>{a}</span><b>{E(b)}</b></p>' for a,b in values(f))+'</div><div><h3>구조를 문장으로</h3>'+''.join(f'<div class="fc"><b>{a}</b>{E(k)}<code lang="en">{E(n[0].upper()+n[1:])}.</code></div>' for a,k,n in R)+f'</div></div><p class="s m">{"얼굴 점은 AI가 그림을 보고 짚었습니다." if f["source"]=="manual" else "얼굴 점은 도구로 뽑았습니다. 눈은 속눈썹 안쪽을 기준으로 잽니다."}</p>'
    return f'<section class="c wide" id="face"><h2><i>8</i>표정<em>표정 이름은 그림을 보고 적음 · 값은 좌표로 계산</em></h2><p><b>{E(e["value"])}</b></p>{bar("세기",lv,str(lv)+"%")}{o}</section>'
cards=[];n=len(LB)
for i,x in enumerate(LB):
    k=x['id'];im=Image.open(x['image']);th=f'assets/thumb/{k}.webp'
    if not os.path.exists(th):im.convert('RGB').resize((300,450),Image.LANCZOS).save(th,quality=80,method=5)
    g=np.asarray(im.convert('L').resize((96,144)),float);con=g.std()/255*100;who='·'.join(KO[c] for c in x['characters']);c=x['camera'];nav=f'<a href="{LB[i-1]["id"]}.html">← 앞 그림</a> · <a href="../index.html">전체 목록</a> · <a href="{LB[(i+1)%n]["id"]}.html">다음 그림 →</a>'
    an='';bd='';cp=''
    for p in x['people']:
        nm=f'<b>{KO[p["character"]]}</b> ' if len(x['characters'])>1 else '';A=p['joint_angles_deg']['value'];nk=dict(right_elbow='오른 팔꿈치',left_elbow='왼 팔꿈치',right_knee='오른 무릎',left_knee='왼 무릎')
        t=[f'{nk[a]} {v}°' for a,v in A.items()]+[f'{z} 기울기 {p[f]["value"]}°' for z,f in (('어깨','shoulder_tilt_deg'),('골반','hip_tilt_deg')) if p[f]['value'] is not None];an+=f'<p class="s">{nm}{", ".join(t) or "잴 수 있는 각도가 없습니다."}</p>'
        f=p['face_position']['value'];H=lambda v,a:a[0] if v<1/3 else a[1] if v<2/3 else a[2]
        cp+=f'<p>{nm}'+(f'얼굴은 가로 <b>{H(f[0],("왼쪽","가운데","오른쪽"))}</b>, 세로 <b>{H(f[1],("위","가운데","아래"))}</b> 구역에 있습니다. ' if f else '')+f'인물이 화면 높이의 <b>{p["frame_height_ratio"]["value"]*100:.0f}%</b>, 너비의 <b>{p["frame_width_ratio"]["value"]*100:.0f}%</b>를 차지합니다.</p>'
        q=[(z['xy'][0]*1024,z['xy'][1]*1536) if z['xy'] else None for z in p['joints_coco17']['value']];ds=lambda a,b:math.dist(q[a],q[b]) if q[a] and q[b] else None
        sw,hw=ds(5,6),ds(11,12);tr=math.dist([(q[5][z]+q[6][z])/2 for z in(0,1)],[(q[11][z]+q[12][z])/2 for z in(0,1)]) if sw and hw else None
        bd+=(f'<p>{nm}</p>' if nm else '')+''.join(bar(a,v/10,f'{v:.0f}px') for a,v in (('어깨 너비',sw),('골반 너비',hw),('어깨~골반',tr)) if v) if sw or hw else f'<p>{nm}관절이 가려져 재지 못했습니다.</p>'
    raw=[PR[k]['prompt']];pb=split(raw[0])+'<p><button class="cp" data-i="0">프롬프트 복사</button></p>'
    ex=x['expression'];pal=x['palette']['value'];sh=skel(x)
    body=f'''<header><div class="w"><div class="s">{nav}</div><h1>{E(x["action"]["value"])}</h1><p class="m">{E(who)} · {E(x["background"]["value"])}</p><span class="pill">{k}</span><span class="pill">{E(c["shot"]["ko"])}</span><span class="pill">{E(c["height"]["ko"])}</span><span class="pill">{E(c["body_direction"]["ko"])}</span><span class="pill">20세</span><span class="pill">GPT로 제작</span></div></header>
<main class="w"><div class="top"><figure class="fig"><div class="im"><img id="im" src="../{x["image"]}" width="1024" height="1536" alt="{E(who)}: {E(x["action"]["value"])}"><svg id="sk" viewBox="0 0 200 300" hidden aria-hidden="true">{sh}</svg><svg id="cg" viewBox="0 0 200 300" hidden aria-hidden="true">{comp(x)}</svg></div><div class="bt"><button data-t="sk" aria-pressed="false">관절선 겹치기</button><button data-t="cg" aria-pressed="false">구도선 겹치기</button><a href="../{x["image"]}">원본 보기</a><a href="../labels/original/{DAY}/{k}.json">라벨 JSON</a></div></figure>
<div>{f'<p class="nt">확인할 점: {E(x["review_note"])}</p>' if x["review_note"] else ""}<div class="g">
<section class="c"><h2><i>1</i>포즈<em>도구로 뽑음</em></h2><svg class="k" viewBox="0 0 200 300" role="img" aria-label="막대 인형">{sh}</svg><p>{E(x["action"]["value"])}</p>{an}</section>
<section class="c"><h2><i>2</i>카메라<em>그림을 보고 적음</em></h2>{cam(x)}<p><b>{E(c["shot"]["ko"])}</b> · {E(c["height"]["ko"])}</p><p>몸 방향: {E(c["body_direction"]["ko"])}<br>시선: {E(c["gaze"]["ko"])}</p><p class="s m">그림은 방향을 나타내는 약도이며, 정확한 각도가 아닙니다.</p></section>
<section class="c"><h2><i>3</i>구도<em>좌표로 계산</em></h2><svg class="k" viewBox="0 0 200 300" role="img" aria-label="구도">{comp(x)}</svg>{cp}</section>
<section class="c"><h2><i>4</i>배경<em>{src(x["background"]["source"])}</em></h2><p>{E(x["background"]["value"])}</p></section>
<section class="c"><h2><i>5</i>헤어<em>미리 정한 값</em></h2>{"".join(f"<p><b>{KO[z]}</b> {HAIR[z]}</p>" for z in x["characters"])}</section>
<section class="c"><h2><i>6</i>의상<em>{src(x["outfit"]["source"])}</em></h2><p>{E(x["outfit"]["value"])}</p></section>
<section class="c"><h2><i>7</i>신체 비율<em>좌표로 계산</em></h2>{bd}<p class="s m">화면에 보이는 길이입니다. 몸을 돌리면 어깨가 좁게 나옵니다.</p></section>
{face_html(x)}
<section class="c wide"><h2><i>9</i>색과 화풍<em>도구로 뽑음</em></h2><div class="sw">{"".join(f'<div style="background:{z["hex"]};width:{z["ratio"]*100:.1f}%"></div>' for z in pal)}</div><div class="sl">{"".join(f'<span>{z["hex"]} {z["ratio"]*100:.0f}%</span>' for z in pal)}</div>{bar("채도",x["saturation"]["value"]*100,f'{x["saturation"]["value"]*100:.0f}')}{bar("밝기",x["brightness"]["value"]*100,f'{x["brightness"]["value"]*100:.0f}')}{bar("대비",con,f"{con:.0f}")}</section>
</div></div></div><section class="pr"><h2>이 그림을 만드는 프롬프트</h2><p class="s m">완성된 그림을 보고 정리한 글입니다. 첨부 없이 글만 넣어 비슷한 그림을 만들 수 있고, 결과는 도구와 시도마다 조금씩 다릅니다.</p>{pb}</section><p class="s">{nav}</p></main>{FOOT}
<script>const P={json.dumps(raw,ensure_ascii=False).replace("</","<\\/")};document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{{const s=document.getElementById(b.dataset.t),h=s.toggleAttribute('hidden');b.setAttribute('aria-pressed',!h);document.getElementById('im').style.opacity=document.querySelector('.im svg:not([hidden])')?.55:1}});document.querySelectorAll('.cp').forEach(b=>b.onclick=async()=>{{try{{await navigator.clipboard.writeText(P[b.dataset.i]);b.textContent='복사했습니다'}}catch(e){{b.textContent='복사하지 못했습니다'}}setTimeout(()=>b.textContent='프롬프트 복사',1600)}})</script></body></html>'''
    open(f'src/{k}.html','w',encoding='utf-8').write(HEAD(f'{x["action"]["value"]} — {who}',f'{who} · {x["background"]["value"]}. 포즈, 카메라, 구도, 프롬프트를 함께 봅니다.',SC,th)+body)
    lv=ex['intensity_percent'];cards.append(dict(k=k,w=x['characters'],a=x['action']['value'],b=x['background']['value'],o=x['outfit']['value'],e=ex['value'],s=c['shot']['value'],h=c['height']['value'],d=c['body_direction']['value'].split('_')[0],v='a' if lv<=30 else 'b' if lv<=60 else 'c',n=k[0]=='n'))
IC='''.fl{position:sticky;top:0;background:#fffffff2;border-bottom:1px solid var(--line);z-index:3;padding:11px 0}.fl .w{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.fl select,.fl input{border:1px solid var(--line);border-radius:9px;padding:7px 10px;background:#fff;color:var(--fg)}.fl input{flex:1;min-width:150px}.ch{border:1px solid var(--line);background:#fff;border-radius:99px;padding:6px 14px}.ch[aria-pressed=true]{background:var(--fg);color:#fff}
.gr{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px;margin-top:18px}.gr a{text-decoration:none;color:inherit;display:block}.gr img{display:block;width:100%;height:auto;aspect-ratio:2/3;border-radius:10px;border:1px solid var(--line);background:#f6f4f1}.gr a:hover img{border-color:var(--ac)}.gr b{display:block;font-size:14px;line-height:1.4;margin-top:7px;font-weight:500}.gr span{font-size:12px;color:var(--mute)}.how{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:6px 26px;margin-top:16px;font-size:14px}.how p{margin:0}
@media(max-width:560px){.gr{grid-template-columns:1fr 1fr;gap:12px}.fl{position:static}.w{padding:0 16px}h1{font-size:23px}}'''
opt=lambda i,l,o:f'<select id="{i}" aria-label="{l}"><option value="">{l}: 전체</option>'+''.join(f'<option value="{a}">{b}</option>' for a,b in o)+'</select>'
pg=HEAD('캐릭터 이미지 347장 — 포즈·카메라·구도 라벨과 프롬프트','연구실 캐릭터 네 명으로 만든 AI 이미지 347장을 포즈, 카메라, 구도, 프롬프트와 함께 공개합니다.',IC,'assets/og.jpg')+f'''<header><div class="w"><p class="s m">img_maker_lab · 연구용 공개 데이터 v0.1</p><h1>캐릭터 이미지 347장 — 포즈·카메라·구도 라벨과 프롬프트</h1><p>하루, 시아, 모아, 작화선생으로 GPT가 그린 그림입니다. 그림을 누르면 막대 인형, 카메라 위치, 구도선, 표정 구조와 이 그림을 만드는 프롬프트를 볼 수 있습니다.</p><div class="how"><p><b>표로 보기</b><br><a href="labels/original/{DAY}/index.csv">index.csv 내려받기</a></p><p><b>파일로 받기</b><br><a href="labels/original/{DAY}/all.jsonl">라벨 전체</a> · <a href="prompts/original/{DAY}/prompts.jsonl">프롬프트 전체</a></p><p><b>값의 출처와 이용 조건</b><br><a href="https://github.com/adminmrobo/img_maker_lab#readme">저장소 안내</a> · <a href="https://github.com/adminmrobo/img_maker_lab/tree/main/labels/original/{DAY}">라벨 설명</a></p></div></div></header>
<div class="fl"><div class="w">{"".join(f'<button class="ch" data-w="{a}" aria-pressed="false">{b}</button>' for a,b in KO.items())}{opt("s","샷",[("full","전신"),("knee_up","무릎·허벅지 위"),("waist_up","허리 위"),("bust","가슴 위")])}{opt("h","카메라 높이",[("eye_level","눈높이"),("low","낮음"),("very_low","아주 낮음"),("high","높음")])}{opt("d","몸 방향",[("front","정면"),("three","비스듬히"),("side","옆모습"),("back","뒤쪽")])}{opt("v","표정 세기",[("a","은은함"),("b","뚜렷함"),("c","강함")])}<input id="q" type="search" placeholder="배경·옷·동작 찾기 (예: 벚꽃, 우산)" aria-label="낱말로 찾기"></div></div>
<main class="w"><p class="s m" id="n" aria-live="polite"></p><div class="gr" id="g"></div><p id="none" hidden>맞는 그림이 없습니다. 조건을 하나 빼 보세요.</p></main>{FOOT}
<script>const D={json.dumps(cards,ensure_ascii=False).replace("</","<\\/")},K={json.dumps(KO,ensure_ascii=False)},$=i=>document.getElementById(i),g=$('g');let w=new Set;D.forEach(x=>{{const a=document.createElement('a');a.href='src/'+x.k+'.html';const i=new Image(300,450);i.loading='lazy';i.src='assets/thumb/'+x.k+'.webp';i.alt=x.a;const b=document.createElement('b');b.textContent=x.a;const s=document.createElement('span');s.textContent=x.w.map(c=>K[c]).join('·');a.append(i,b,s);g.append(a);x.el=a;x.t=[x.k,x.a,x.b,x.o,x.e].join(' ').toLowerCase()}});
function f(){{const q=$('q').value.trim().toLowerCase().split(/\\s+/).filter(Boolean);let n=0;D.forEach(x=>{{const ok=(!w.size||[...w].every(c=>x.w.includes(c)))&&['s','h','d','v'].every(i=>!$(i).value||x[i]===$(i).value)&&q.every(t=>x.t.includes(t));x.el.hidden=!ok;n+=ok}});$('n').textContent=n+'장';$('none').hidden=n>0}}
document.querySelectorAll('.ch').forEach(b=>b.onclick=()=>{{const c=b.dataset.w;w.has(c)?w.delete(c):w.add(c);b.setAttribute('aria-pressed',w.has(c));f()}});['s','h','d','v'].forEach(i=>$(i).onchange=f);$('q').oninput=f;f()</script></body></html>'''
open('index.html','w',encoding='utf-8').write(pg)
G=Image.new('RGB',(1200,630),'white')
for i,k in enumerate(('new_33_moa','new_34_haru','new_35_sia','new_36_teacher')):G.paste(Image.open(f'originals/{DAY}/{k}.webp').convert('RGB').resize((300,450)).crop((0,0,300,450)).resize((300,450)),(i*300,90))
G.save('assets/og.jpg',quality=88);print(n,'pages')
