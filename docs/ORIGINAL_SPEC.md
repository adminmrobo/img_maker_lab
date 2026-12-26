# 원본 이미지 제작·페이지 지침 (2026-12-26)

본보기: https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/src/src_511.html
본보기의 열 가지 구조 분해와 GPT 프롬프트·결과 배치를 따르고, 아래 "바꾸는 점"만 다르게 한다.

**범위:** 이 저장소는 GPT로 원본 이미지를 만드는 일까지만 다룬다. 로컬·Qwen 앱·제미나이로 그려 견주는 일은 원본을 확정한 뒤 다른 작업에서 한다.

## 낱말
- **샘플**: 수집한 공개 AI 생성 그림. 싣지 않는다.
- **원본**: 샘플을 참고해 연구실 캐릭터로 GPT가 새로 그린 그림. 이 저장소의 결과물.

## 원본 한 장의 제작 순서
1. 샘플 기록: 출처 주소, AI 생성 표시, 수집 날짜(비공개 파일)
2. 거르기: 인물이 10대로 보이거나 학생 차림인데 몸을 강조한 것은 뺀다. 10대로 보여도 평범한 그림은 구도·표정·배경만 쓰고, 학생복은 어른 일상복으로, 학교는 다른 장소로 바꾼다. 로고·글자·서명은 원본에 옮기지 않는다
3. 배역과 ref 나이 정하기: v0.1은 네 사람 모두 20세로 통일한다. 갤러리 ref는 20·23·25·27·30·33세가 있다
4. GPT로 원본 생성(중간에 결과를 확인하지 않고 끝 번호까지 연속 생성) → 모두 끝난 뒤 검수 → 확정
5. 확정한 원본에서 열 가지 구조 분해를 새로 뽑는다
6. 페이지 생성

## GPT 참고 그림 순서
1 샘플(구도·포즈·배경·의상) · 2 인물 없는 화풍 이미지(정물, `refs/style/`) · 3 갤러리 ref 얼굴 시트 · 4 갤러리 ref 전신 시트

## 넣거나 뺄 수 있는 것
| 인물 | 항상 지킴 | 기본으로 넣고, 부딪히면 뺌 | 뺀 모습의 ref (25세) |
|---|---|---|---|
| 하루 | 분홍 긴 머리, 앞머리 가운데 남색 줄, 파란 눈 | 정수리 번 2개 | `ref_haru_25_hairdown_*` |
| 시아 | 긴 흑발 생머리, 회색 눈 | 은색 물방울 귀걸이 | `ref_sia_25_noearring_*` |
| 모아 | 애시 베이지 긴 웨이브 머리, 호박색 눈 | 왼쪽 귀 위 흰 리본 | `ref_moa_25_noribbon_*` |
| 작화선생 | 짙은 남색 단발, 가는 회색 눈 | 없음 | 없음 |

모자·후드·헬멧·헤드폰, 누운 자세, 다른 귀걸이나 머리 모양이 중요한 장면처럼 **실제로 부딪힐 때만** 뺀다. 뺄 때는 글로 지우지 않고 뺀 모습의 ref를 쓴다. 모아의 프릴 머리띠와 작화선생의 연필 핀은 늘 뺀다. 원본 라벨의 `optional`에 무엇을 넣고 뺐는지 적는다.

## 얼굴과 나이 표현 기준 (네 사람 공통, 2026-12-26)
- 턱선: 뾰족한 V형을 피하고 부드러운 타원형으로 그린다.
- 볼: 자연스러운 볼륨을 지킨다. 광대의 음영 줄을 넣지 않는다.
- 나이: 주름이나 눈 밑 선이 아니라 눈매와 표정의 작은 변화로 나타낸다. 설정 나이보다 들어 보이지 않게 한다.
- 인상: 인물의 고유한 인상(시아는 차분하고 지적임)은 그대로 둔다. 모두 성인으로 보이게 한다.

## GPT 프롬프트 틀
```text
Illustration, vertical 2:3.
Layout: use reference image 1 for the layout only - its pose, body angle, hand positions, camera angle and height, framing, composition, background, props and lighting.
Outfit: use the garments of the person in reference image 1, fitted to the body of the character in reference image 4.
Character: {이름}, a {나이}-year-old adult woman, {고정값}. Take her face, hair and eyes from reference image 3 and her body build, shoulder width and head-to-body proportions from reference image 4, not from reference image 1. Do not copy the plain T-shirt and trousers of the reference sheets. Draw only her, as the single person in the picture.
Art style: follow reference image 2 for line art, shading, colour palette, lighting and texture only; do not copy any object from it. Eyes: {화풍 카드의 eyes 문장}.
Do not copy the original person's face, hair or body; she must look clearly like the character described, an adult with adult proportions, never childlike or teenage.
No text, letters, numbers, logos or signatures in the image.
```

## 페이지 구성
| 구역 | 내용 | 어디서 뽑나 |
|---|---|---|
| 머리글 | 번호, 원본 크기, 인물, ref 나이, 화풍 묶음, base 개정 번호 | 기록 |
| 1 포즈 | 관절점 17개, 자세·손 설명 | 원본 |
| 2 카메라 | 몸 방향, 높이, 샷 크기, 빛 | 원본 |
| 3 구도 | 얼굴 위치, 인물이 차지하는 높이·너비 | 원본 |
| 4 배경 | 장소, 소품 | 원본 |
| 5 헤어 | 고정값, 달라진 곳 | 원본 |
| 6 의상 | 옷 종류, 길이, 색 | 원본 |
| 7 신체 비율 | 어깨·엉덩이·몸통 길이, ref 목표값과 차이 | 원본 |
| 8 피부색 비율 | 색만 / 관절점 영역 안 | 원본 |
| 9 감정 | 표정, 세기 %, 시선 | 원본 |
| 10 화풍 | 대표색 5개, 채도·밝기·대비, 화풍 카드 | 원본 |
| 구조도 여섯 겹 | 인물, 얼굴, 동작, 구도, 지형·사물, 빛·옷. 겹마다 켜고 끄기, 겹쳐 보기, 좌표 JSON (`STRUCTURE_SPEC.md`) | 원본 |
| GPT 프롬프트와 원본 | 인물별 원본, 실제로 돌린 프롬프트, 참고 그림, GPT 모델 이름, 크기, 만든 날짜 | 실행 기록 |

## 바꾸는 점 (본보기와 비교)
1. 구조 분해를 샘플이 아니라 **원본**에서 뽑는다. 페이지의 값이 공개하는 그림과 일치한다.
2. 신체 비율을 샘플이 아니라 **갤러리 ref**에서 가져온다. 본보기 문장은 "keep the body proportions of reference image 1"이었다.
3. 참고 그림에 ref 전신 시트를 더하고, 인물 나이를 ref 나이로 적는다.
4. 여섯 겹 구조도와 좌표 JSON을 더한다. 본보기에 없던 얼굴, 동작, 구도, 지형·사물과의 관계를 모두 담는다.
5. 의상에 옷 길이를 꼭 적는다(본보기의 장면 카드에는 길이 항목이 없었다).
6. 화풍 이미지는 인물이 없는 정물로 새로 만든다. 예전 화풍 이미지에는 모아의 머리띠와 작화선생의 연필 핀이 들어 있어 쓰지 않는다. 눈 표현은 정물에 없으므로 글로 적는다.
7. 로컬 결과, 로컬 프롬프트, 변화 카드, 눈금 점수, 비율 보정 구역은 넣지 않는다.
