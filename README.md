# img_maker_lab — 구조도와 라벨을 짝지은 캐릭터 이미지 연구용 공개 데이터

연구실 캐릭터로 만든 원본 이미지에 구조도, 라벨, 프롬프트를 짝지어 공개합니다. 공개된 AI 생성 그림을 참고해 GPT로 새로 그렸으며, **이미지는 모두 AI로 만들었습니다.** 참고한 그림은 싣지 않습니다. 등장인물은 모두 가상의 20세 이상 성인입니다.

**웹페이지로 보기: https://adminmrobo.github.io/img_maker_lab/**

> 상태: 원본 v0.1 347장과 라벨, 구조도 두 겹(동작·구도), 프롬프트를 올렸습니다(2026-12-27). 나머지 구조도 네 겹(인물, 얼굴, 지형·사물, 빛·옷)은 준비 중입니다. 확정본은 [docs/CONFIRMED.md](docs/CONFIRMED.md)에 있습니다.

## 담긴 것
| 폴더 | 내용 |
|---|---|
| `originals/` | 원본 이미지 347장(WebP) |
| `structure/` | 구조도. 지금은 동작(관절선)과 구도 두 겹 |
| `refs/base/` | 캐릭터의 기존 얼굴·전신 그림(개정 방식) |
| `refs/gallery/` | 나이별 얼굴·전신 시트 |
| `refs/style/` | 인물 없는 화풍 이미지 11장 |
| `fewshot/` | 그림을 구조도와 라벨로 바꾸는 예시 짝 |
| `labels/original/` | 원본의 포즈·카메라·구도·배경·의상·표정·색 라벨. 표로 보려면 [index.csv](labels/original/2026-12-27/index.csv) |
| `labels/ref/`, `labels/style/` | ref의 목표값과 잰 값, 화풍 이미지 라벨 |
| `prompts/` | 실제로 돌린 프롬프트와 참고 그림 목록 |
| `index.html`, `src/`, `assets/` | 웹페이지(목록과 그림마다의 상세 페이지) |
| `tools/`, `docs/` | 제작 코드와 지침 |

새 작업은 폴더마다 날짜 폴더(`YYYY-MM-DD`)에 쌓습니다. 규칙은 [docs/FOLDER_RULES.md](docs/FOLDER_RULES.md), 원본 제작은 [docs/ORIGINAL_SPEC.md](docs/ORIGINAL_SPEC.md), 구조도와 라벨은 [docs/STRUCTURE_SPEC.md](docs/STRUCTURE_SPEC.md)에 있습니다.

## 라벨의 출처
값마다 `design`(미리 정함), `auto`(도구가 뽑음), `manual`(AI가 그림을 보고 적음), `computed`(좌표로 계산)를 적습니다.

## 이용 조건
| 대상 | 조건 |
|---|---|
| 라벨, 구조도, 프롬프트, 문서 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ko) |
| 코드 | [MIT](LICENSE-CODE) |
| 이미지 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.ko). GPT로 만든 이미지이므로 OpenAI 약관에 따라 OpenAI와 경쟁하는 모델을 개발하는 데 쓸 수 없습니다 |

캐릭터의 이름과 상표 권리는 위 조건으로 허락하지 않습니다.

## 알아 둘 점
- GPT 이미지는 시드를 고정할 수 없어 같은 프롬프트로도 똑같은 그림이 나오지 않습니다.
- 라벨은 AI와 도구로 만든 값이라 틀린 곳이 있을 수 있습니다. 불확실한 그림에는 `review_note`를 적었습니다.
- 캐릭터 네 명과 GPT 모델 한 계열로 만든 데이터입니다.

글 · 안상선 ((주)M-Robo 대표) · [저자 소개](https://adminmrobo.github.io/who_am_i/who_am_i.html)
