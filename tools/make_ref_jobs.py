import json,csv
from PIL import Image
import sys
R=(sys.argv[1] if len(sys.argv)>1 else '..').rstrip('/')+'/'   # 연구실 저장소들이 있는 폴더
for n in('haru','sia','moa','teacher'): Image.open(R+f'fruitfly-lab-pose-female-member/refs/{n}_face.png').save(f'refs/{n}_face.png')
for n in('haru','sia','moa'): Image.open(R+f'drawing_lab_04/assets/refs/{n}_anime_base.png').save(f'refs/{n}_body.png')
Image.open(R+'fruitfly-lab-pose-female-member/images/teacher/P01_stand__C1_eye__B.webp').convert('RGB').save('refs/teacher_body.png')
C={
'haru':dict(ko='하루',ages=(20,23,25,27,30,33),en='Haru',id='long straight pink hair with navy streaks, one thick navy streak down the center of the bangs, two round hair buns, blue eyes',
 keep=['분홍 긴 머리','번 2개','앞머리 가운데 남색 줄','파란 눈'],drop=[],no='',h=163,heads=7.0,sh='average shoulders',sk='보통 어깨',build='light, active adult build',bk='가볍고 활동적인 체격',face='soft oval face',fk='부드러운 달걀형'),
'sia':dict(ko='시아',ages=(20,23,25,27,30,33),en='Sia',id='long straight jet-black hair with side-swept bangs, gray eyes, small silver drop earrings',
 keep=['긴 흑발 생머리','옆으로 넘긴 앞머리','회색 눈','은색 물방울 귀걸이'],drop=[],no='No hair ornaments.',h=168,heads=7.2,sh='slightly narrow, level shoulders',sk='조금 좁고 반듯한 어깨',build='tall, slender adult build',bk='키가 크고 날씬한 체격',face='slim oval face with a defined chin',fk='갸름하고 턱선이 또렷함'),
'moa':dict(ko='모아',ages=(20,23,25,27,30,33),en='Moa',id="long wavy ash-beige hair, amber eyes, one white ribbon over her LEFT ear (viewer's right in the front view)",
 keep=['애시 베이지 긴 웨이브 머리','호박색 눈','왼쪽 귀 위 흰 리본'],drop=['흰 프릴 머리띠'],no='IMPORTANT: remove the white frilled headband seen in the reference; the top of her head is bare hair with a natural hairline and parting.',h=160,heads=6.8,sh='gently rounded shoulders',sk='둥근 어깨',build='soft, medium adult build',bk='부드러운 보통 체격',face='soft round-oval adult face',fk='둥근 달걀형'),
'teacher':dict(ko='작화선생',ages=(20,23,25,27,30,33),en='the drawing teacher',id='navy-black chin-length bob, calm narrow gray eyes, defined nose',
 keep=['짙은 남색 단발','차분하고 가는 회색 눈','또렷한 코'],drop=['머리의 연필(핀)'],no='IMPORTANT: remove the yellow pencil from her hair; nothing is tucked into her hair or behind her ears.',h=170,heads=7.4,sh='straight, slightly broad shoulders',sk='곧고 조금 넓은 어깨',build='tall, upright adult build',bk='키가 크고 곧은 체격',face='long oval face with visible cheekbones',fk='긴 달걀형, 광대가 보임')}
HV=lambda n:f' The {n} reference image shows her hair from the three-quarter side and from the back: use it only for hair shape, length, flow, streak placement and the position of buns or ribbon. Ignore everything else in it (clothes, choker, belt, earrings, pencil, headband).'
LOOK={
20:('fully grown adult features, smooth skin, firm jawline','다 자란 성인 얼굴, 매끈한 피부, 단단한 턱선'),
23:('adult features, smooth skin, slightly leaner cheeks, clear jawline','볼이 조금 갸름해지고 턱선이 분명함'),
25:('adult features, lean cheeks, clear jawline, defined nose bridge','볼이 갸름하고 턱선과 콧대가 또렷함'),
27:('adult features, visibly leaner cheeks than at 25, cheekbones starting to show, slightly narrower eyes, a slightly longer-looking lower face','광대가 드러나기 시작하고 눈이 조금 가늘어짐'),
30:('clearly older than at 25: slim cheeks with a light shadow under the cheekbones, defined jawline, noticeably narrower calm eyes with a visible upper eyelid fold, one very faint short line under each eye','광대와 턱선이 또렷하고 눈매가 차분함'),
33:('clearly older than at 25, and the difference must be visible at a glance: hollowed slim cheeks with a clear shadow under the cheekbones, sharper jawline, narrower calm eyes with a deeper upper eyelid fold, a short thin line under each eye and a faint line beside the mouth, slightly thinner lips','광대가 뚜렷하고 눈 밑 선이 아주 옅게 보임')}
def look(a): return f'an adult face at age {a}: '+LOOK[a][0],LOOK[a][1]
# 25세 = 1.00 으로 둔 너비 비율(예시값): 어깨, 허리, 골반
BODY={
20:((.98,.96,.97),'fully grown adult frame on the lean side, light muscle tone, slightly slimmer torso than at 25','다 자란 성인 골격, 마른 편, 근육이 가벼움'),
23:((.99,.98,.99),'fully grown adult frame, light and toned, torso very slightly slimmer than at 25','25세보다 몸통이 아주 조금 가늘고 탄탄함'),
25:((1.,1.,1.),'fully grown adult frame, balanced and toned','기준 체형, 균형 잡히고 탄탄함'),
27:((1.01,1.02,1.01),'adult frame, slightly more solid shoulders and torso than at 25','어깨와 몸통이 조금 더 단단해짐'),
30:((1.02,1.05,1.03),'settled adult frame, more solid shoulders and rib cage, slightly fuller waist, hips and upper arms than at 25','골격이 자리 잡고 흉곽·허리·골반·위팔이 조금 넓어짐'),
33:((1.03,1.08,1.05),'settled, sturdy adult frame, visibly more solid shoulders and rib cage, fuller waist, hips, upper arms and thighs than at 25, calm stable stance','체격이 가장 단단하고 몸통·팔·허벅지에 무게감이 있음')}
STY='Style: clean modern anime illustration, thin line art, soft cel shading, even neutral light, no strong shadows, plain pure white background.'
def base(age): return f'''The woman is a {age}-year-old adult with an adult face and adult proportions (horizontally longer eyes, a defined nose); never childlike or teenage.
Neutral character model sheet for reference; everyday modest clothing, neutral posture.
No school uniforms or school clothing.
Not resembling any real person or famous character; no text, letters, numbers, labels or logos in the image.'''
jobs=[];lab=[]
for k,c in C.items():
 for a in c['ages']:
  bw,be,bk2=BODY[a];le,lk=look(a);pid=f'{k}_{a}'
  who=f"Character: {c['en']}, a {a}-year-old adult woman, {c['id']}. Face: {c['face']}, {le}. {c['no']}".strip()
  same='All three views show the same woman with identical hair, face and age.'
  fkey=f'ref_{pid}_face';bkey=f'ref_{pid}_body'
  jobs.append(dict(key=fkey,size='1536x1024',refs=([f'refs/{k}_face.png']+([f'refs/{k}_hair_views.png'] if k=='haru' else []) if a==25 else [f'out:ref_{k}_25_face',f'refs/{k}_face.png']),page='refs/gallery',part='얼굴 시트',alt=f"{c['ko']} {a}세 얼굴 세 방향",prompt=f'''Character face model sheet, wide 3:2.
Layout: three head-and-shoulders views in one row, equal size, evenly spaced: left = front view, center = three-quarter view turned toward the viewer's left, right = left-facing side profile. Eye level is aligned across all views.
{who}
{'Use the reference image only for her identity (hair, eyes); redraw the face at the stated age.'+(HV('second') if k=='haru' else '') if a==25 else 'The first reference image is the approved model sheet of the same woman at 25: keep the layout, hair, eye color and face shape, and change only the age features. Make the age change clearly visible. The second reference image is only for her identity.'}
Expression: neutral, mouth closed, looking straight ahead. Outfit: plain light-gray crew-neck T-shirt.
{same}
{STY}
{base(a)}'''))
  jobs.append(dict(key=bkey,size='1536x1024',refs=[f'out:{fkey}']+(([f'refs/{k}_hair_views.png'] if k!='sia' else []) if a==25 else [f'out:ref_{k}_25_body'])+[f'refs/{k}_body.png'],page='refs/gallery',part='전신 시트',alt=f"{c['ko']} {a}세 전신 세 방향",prompt=f'''Character full-body model sheet, wide 3:2.
Layout: three full-body standing views in one row, same scale, head to shoes fully visible, feet on one common ground line: left = front view, center = three-quarter view turned toward the viewer's left, right = back view.
{who}
The first reference image fixes her face, hair and age. {(HV('second')[1:]+' ' if k!='sia' else '') if a==25 else 'The second reference image is the approved full-body sheet of the same woman at 25: keep the layout, height, pose and outfit, and change only the body build as described below. '}The last reference image is only for her overall identity; do NOT copy its outfit, accessories or pose.
Body: {c['build']}, {c['sh']}, about {c['heads']} heads tall, natural adult anatomy. Build at age {a}: {be}. Height and head size are the same at every age.
Pose: standing upright, weight on both feet, arms relaxed slightly away from the body, hands open.
Outfit: plain light-gray crew-neck T-shirt, plain charcoal straight long trousers, plain white sneakers; no patterns, no accessories.
{same}
{STY}
{base(a)}'''))
  for key,views in((fkey,['front','three_quarter','side']),(bkey,['front','three_quarter','back'])):
   lab.append(dict(id=key,file=f'{key}.png',character=k,name_ko=c['ko'],age=a,sheet='face' if 'face' in key else 'body',views_left_to_right=views,
    identity_keep=c['keep'],removed=c['drop'],face_shape=c['fk'],age_features=lk,height_cm_example=c['h'],heads_tall_target=c['heads'],shoulders=c['sk'],build=c['bk'],build_at_age=bk2,width_ratio_vs_25_example=dict(shoulder=bw[0],waist=bw[1],hip=bw[2]),
    outfit='무늬 없는 회색 티셔츠' + ('' if 'face' in key else ', 짙은 회색 긴바지, 흰 운동화'),expression='무표정',ai_generated=True,label_source='design_input',measured=None,review_status='pending'))
V={'sia':('noearring','귀걸이 없음','remove both silver drop earrings completely; her ears are bare, with no earrings or piercings',{'earrings':False}),
'haru':('hairdown','번 없음(푼 머리)','remove both round hair buns completely; all of her pink hair is worn down, long and straight, with a natural smooth crown. Keep the thick navy streak down the center of the bangs and the navy streaks',{'hair_state':'down'}),
'moa':('noribbon','리본 없음','remove the white ribbon over her left ear completely; no headband and no hair ornaments. Keep the long wavy ash-beige hair',{'ribbon':False})}
D={'sia':{'earrings':True},'haru':{'hair_state':'buns'},'moa':{'ribbon':True},'teacher':{}}
for l in lab: l['variant']='default';l['optional']=D[l['character']]
import copy
for k,(vk,vko,vt,opt) in V.items():
 for sh in('face','body'):
  src=f'ref_{k}_25_{sh}';key=f'ref_{k}_25_{vk}_{sh}'
  refs=[f'out:{src}']+([f'out:ref_{k}_25_{vk}_face'] if sh=='body' else [])
  jobs.append(dict(key=key,size='1536x1024',refs=refs,page='refs/gallery',part='변형 ref',alt=f"{C[k]['ko']} 25세 {'얼굴' if sh=='face' else '전신'} 세 방향, {vko}",prompt=f"""Recreate the character model sheet of the first reference image, wide 3:2, with exactly one change in all three views: {vt}.{" The second reference image shows the same change on her face; match it." if sh=='body' else ''}
Keep everything else identical: the same 25-year-old adult woman, face, eyes, hair color, body build, outfit, pose, layout, scale, line art, lighting and plain white background.
She is an adult with adult proportions, never childlike or teenage. No text, letters, numbers, labels or logos in the image."""))
  l=copy.deepcopy(next(x for x in lab if x['id']==src));l.update(id=key,file=key+'.png',variant=vk,optional=opt);lab.append(l)
open('jobs.jsonl','w').write('\n'.join(json.dumps(j,ensure_ascii=False) for j in jobs)+'\n')
json.dump(dict(note='design_input = 그림을 만들기 전에 정한 목표값. 완성 후 잰 값은 measured에 따로 적는다. 키, 등신, 너비 비율은 예시값. 너비 비율은 같은 인물의 25세를 1.00으로 둔 값.',items=lab),open('labels.json','w'),ensure_ascii=False,indent=1)
w=csv.DictWriter(open('labels.csv','w',encoding='utf-8-sig',newline=''),lab[0].keys());w.writeheader()
for l in lab: w.writerow({k:(' | '.join(v) if isinstance(v,list) else v) for k,v in l.items()})
assert len(jobs)==54==len(lab) and min(l['age'] for l in lab)>=20
