"""표정 구조(라벨의 faces)를 코멘트, 프롬프트 문장, SVG로 바꾼다. make_site.py와 make_prompts.py가 함께 쓴다."""
BROW=dict(haru='#d6457a',sia='#2b2731',moa='#8a6a50',teacher='#2b2d4f')
def lr(v,ko=True):return ('왼쪽' if v<0 else '오른쪽') if ko else ('left' if v<0 else 'right')
def comment(f):
    """[(항목, 우리말, 영어)] 와 짧은 요약"""
    m=f['measure'];R=[];ops=[e['open'] for e in f['eyes']];o=m['eye_open'];side=f['view']=='side'
    if side and max(e['bottom'] is not None for e in f['eyes']):z=('옆에서 보이는 한쪽 눈을 뜨고 있습니다.','one eye visible from the side, open','옆에서 보이는 눈')
    elif o is None:z=('선글라스에 가려 눈 모양은 재지 않았습니다.','eyes seen through sunglasses','선글라스')
    elif max(ops)==0:z=('눈을 감아 속눈썹이 한 줄로 보입니다.','eyes closed, lashes forming a single curved line','감은 눈')
    elif min(ops)==0:z=(f'그림 {lr(-1 if ops[0]==0 else 1)} 눈을 감아 윙크합니다.',f"winking, the eye on the {lr(-1 if ops[0]==0 else 1,0)} of the picture closed, the other open",'윙크')
    elif o<.36:z=('윗눈꺼풀을 내려 가늘게 뜹니다.','eyes narrowed with lowered upper lids','가늘게 뜬 눈')
    elif o<.45:z=('윗눈꺼풀에 힘을 빼고 조금 가늘게 뜹니다.','eyes slightly narrowed with relaxed upper lids','힘을 뺀 눈')
    elif o<.53:z=('눈을 자연스럽게 뜹니다.','eyes naturally open','자연스럽게 뜬 눈')
    else:z=('눈을 크고 둥글게 뜹니다.','eyes wide and round','크게 뜬 눈')
    s=m['iris_shift'];ko,en,se=z
    if s is not None and abs(s)>=.08 and not side:ko=ko+f' 눈동자는 그림 {lr(s)}으로 조금 치우쳐 있습니다.';en+=f", irises shifted slightly to the {lr(s,0)} of the picture"
    R.append(('눈',ko,en))
    b,h=m['brow_inner_up_deg'],m['brow_height']
    if b is None:R.append(('눈썹','옆에서 보여 한쪽만 그렸습니다.','one eyebrow visible, softly curved'))
    else:
        if b<-3:q=('안쪽을 낮추고 바깥쪽을 올려 또렷한 인상을 줍니다.','eyebrows with lowered inner ends, giving a sharp look')
        elif b<8:q=('힘을 빼고 눈과 거의 나란히 둡니다.','relaxed eyebrows almost parallel to the eyes')
        else:q=('안쪽을 높이고 바깥쪽으로 부드럽게 내립니다.','eyebrows with raised inner ends, sloping softly outward')
        if h>=.65:q=(q[0]+' 눈에서 멀리 올라가 있습니다.',q[1]+', raised high above the eyes')
        elif h<=.5:q=(q[0]+' 눈에 가깝게 내려와 있습니다.',q[1]+', set close to the eyes')
        R.append(('눈썹',)+q)
    g,c=m['mouth_open'],m['corner_lift']
    if g<.13:
        if c is None:q=('입을 다물었습니다.','mouth closed','다문 입')
        elif c>=.1:q=('다문 채 입꼬리를 또렷하게 올립니다.','mouth closed, corners clearly raised','또렷이 올라간 입꼬리')
        elif c>=.03:q=('다문 채 입꼬리만 살짝 올립니다.','mouth closed, corners slightly raised','살짝 올라간 입꼬리')
        elif c>-.1:q=('다문 입술선이 거의 곧습니다.','mouth closed, lip line nearly straight','곧은 입술선')
        else:q=('다문 채 입꼬리가 조금 내려가 있습니다.','mouth closed, corners slightly lowered','조금 내려간 입꼬리')
    elif g<.28:q=('입술을 살짝 벌립니다.','lips slightly parted','살짝 벌린 입')
    elif m['mouth_round']:q=('입을 작고 둥글게 벌립니다.','small rounded open mouth','둥글게 벌린 입')
    elif g<.5:q=('입을 벌려 입안이 보입니다.','mouth open','벌린 입')
    else:q=('입을 크게 벌립니다.','mouth wide open','크게 벌린 입')
    R.append(('입',q[0],q[1]));a=m['head_roll_deg'];hs=''
    if a is None:R.append(('고개','옆얼굴이라 기울기는 재지 않았습니다.','face shown in profile'))
    elif abs(a)<4:R.append(('고개','거의 똑바로 세웁니다.','head almost upright'))
    else:
        w='조금' if abs(a)<10 else '뚜렷하게' if abs(a)<20 else '크게';R.append(('고개',f'그림 {lr(a)}으로 {w}({abs(a):.0f}°) 기울입니다.',f"head tilted about {abs(a):.0f} degrees toward the {lr(a,0)} of the picture"));hs=f', 그림 {lr(a)}으로 기울인 고개'
    return R,f'{se}, {q[2]}{hs}'
def values(f):
    m=f['measure'];v=[];o=m['eye_open'];a=m['head_roll_deg']
    v.append(('고개 기울기','재지 않음' if a is None else '거의 없음' if abs(a)<1 else f'{abs(a):.0f}° (그림 {lr(a)}으로)'))
    ops=[e['open'] for e in f['eyes']]
    v.append(('눈의 높이 ÷ 너비','재지 않음' if o is None else '감음' if max(ops)==0 else f'{o:.2f}배'+(' (한쪽은 감음)' if min(ops)==0 else '')))
    i=m['iris_shift'];v.append(('눈동자 위치','재지 않음' if i is None or f['view']=='side' else '가운데' if abs(i)<.08 else f'그림 {lr(i)}으로 치우침'))
    b=m['brow_inner_up_deg'];v.append(('눈썹 기울기','재지 않음' if b is None else '나란함' if abs(b)<1 else f"{abs(b):.0f}° ({'안쪽' if b>0 else '바깥쪽'}이 높음)"))
    g=m['mouth_open'];c=m['corner_lift']
    v.append(('입 벌림 ÷ 입 너비','다묾' if g<.13 else f'{g:.2f}배'))
    if g<.13:v.append(('입꼬리 높이 ÷ 입 너비','재지 않음' if c is None else f"{c:+.2f}배"))
    return v
def cr(p):
    q=[p[0]]+list(p)+[p[-1]];s=f'M{p[0][0]:.1f},{p[0][1]:.1f}'
    for i in range(1,len(q)-2):
        a,c,d,e=q[i-1],q[i],q[i+1],q[i+2];s+=f'C{c[0]+(d[0]-a[0])/6:.1f},{c[1]+(d[1]-a[1])/6:.1f} {d[0]-(e[0]-c[0])/6:.1f},{d[1]-(e[1]-c[1])/6:.1f} {d[0]:.1f},{d[1]:.1f}'
    return s
def svg(f,W,H,u,uid):
    """u: 선 굵기 단위(px). 좌표는 0~1이므로 W,H를 곱한다"""
    P=lambda p:(p[0]*W,p[1]*H);L=lambda a:[P(p) for p in a]
    ln=lambda d,c,w,x='':f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w*u:.1f}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
    s=ln(cr(L(f['contour'])),'#8b98a5',1.1);dash=f'stroke-dasharray="{2.6*u:.1f} {2.2*u:.1f}"';mid=lambda a:(sum(p[0] for p in a)/len(a),sum(p[1] for p in a)/len(a))
    if len(f['eyes'])==2 and f['view']!='side':
        c=[mid(L(e['top']+(e['bottom'] or []))) for e in f['eyes']];d=(c[1][0]-c[0][0],c[1][1]-c[0][1]);s+=ln(f'M{c[0][0]-d[0]*.42:.1f},{c[0][1]-d[1]*.42:.1f}L{c[1][0]+d[0]*.42:.1f},{c[1][1]+d[1]*.42:.1f}','#0f8f84',.8,dash)
        ml=L(f['mouth']['line'])[1];b=mid([L(f['brows'][0])[2],L(f['brows'][1])[0]]);x=[b,P(f['nose']),ml]
        if len(f['contour'])==5:x.append(L(f['contour'])[2])
        s+=ln(cr(x),'#0f8f84',.8,dash)
    for i,e in enumerate(f['eyes']):
        if e['bottom'] is None:s+=ln(cr(L(e['top'])),'#2458d6',1.6);continue
        q=L(e['top']+e['bottom'][::-1]);pt=' '.join(f'{x:.1f},{y:.1f}' for x,y in q);s+=f'<polygon points="{pt}" fill="#2458d6" fill-opacity=".16" stroke="#2458d6" stroke-width="{.9*u:.1f}" stroke-linejoin="round"/>'
        if e['iris']:s+=f'<clipPath id="{uid}{i}"><polygon points="{pt}"/></clipPath><circle cx="{e["iris"][0]*W:.1f}" cy="{e["iris"][1]*H:.1f}" r="{e["iris"][2]*W:.1f}" fill="#2458d6" fill-opacity=".85" clip-path="url(#{uid}{i})"/>'
    for b in f['brows']:s+=ln(cr(L(b)),BROW[f['character']],2.8)
    n=P(f['nose']);s+=f'<circle cx="{n[0]:.1f}" cy="{n[1]:.1f}" r="{1.4*u:.1f}" fill="#8b98a5"/>';m=L(f['mouth']['line'])
    if f['measure']['mouth_open']<.13 or not f['mouth']['lower']:s+=ln(cr(m),'#e8731a',1.8)
    else:s+=f'<path d="{cr(m)}{cr([m[2],P(f["mouth"]["lower"]),m[0]]).replace("M","L",1)}Z" fill="#e8731a" fill-opacity=".3" stroke="#e8731a" stroke-width="{1.2*u:.1f}" stroke-linejoin="round"/>'
    return s
def frame(f,W,H):
    a=[(p[0]*W,p[1]*H) for p in f['contour']+[q for b in f['brows'] for q in b]];x=[p[0] for p in a];y=[p[1] for p in a];S=max(max(x)-min(x),max(y)-min(y))*1.55;cx,cy=(max(x)+min(x))/2,(max(y)+min(y))/2-S*.06
    return cx-S/2,cy-S/2,S
