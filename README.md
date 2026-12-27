# SD건담 가샤폰 워즈 Wii 한글패치

Wii 일본판 **SD건담 가샤폰 워즈(SDガンダム ガシャポンウォーズ, SD9JAF)**의 비공식 한국어 패치입니다. 시나리오 대사와 메뉴, 유닛·무기 이름과 설명은 물론 그림 글자와 동영상 자막까지 한국어로 바꿨습니다.

[패치 다운로드](https://github.com/snake759494/sd-gundam-gashapon-wars-wii-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [패스워드 대응표](docs/PASSWORD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![타이틀 화면](docs/images/01_title.png)

릴리즈에 첨부한 파일은 한글패치 **SD_Gundam_Gashapon_Wars_Wii_KO_v1.1.xdelta** 하나입니다. 저장소에는 제작 도구와 한국어 번역만 공개하며, 게임 원본, 패치를 적용한 게임, 일본어 원문, 글꼴 파일은 넣지 않았습니다.

## 게임 소개
반다이남코게임스가 2010년 6월 24일 일본에서 발매한 액션·시뮬레이션 게임입니다. 2005년 게임큐브로 나온 같은 이름의 게임을 Wii로 옮기고 새 모드를 더했습니다. 맵에서 유닛을 움직여 거점을 빼앗고, 적과 부딪치면 최대 3기의 유닛을 직접 조작해 싸웁니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 일본판 ISO**를 준비합니다. xdelta는 **압축하지 않은 ISO**에만 적용됩니다.
   - RVZ·WBFS라면 Dolphin 게임 목록에서 우클릭 → **파일 변환** → 형식 **ISO**로 바꿉니다. "쓰레기 데이터 제거"는 끄세요. 켜면 해시가 달라집니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\SD Gundam - Gashapon Wars (Japan).iso'`
2. xdeltaUI 같은 도구로 원본에 `SD_Gundam_Gashapon_Wars_Wii_KO_v1.1.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 ISO, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "SD Gundam - Gashapon Wars (Japan).iso" SD_Gundam_Gashapon_Wars_Wii_KO_v1.1.xdelta "SD Gundam - Gashapon Wars (Korean).iso"`
3. 만들어진 ISO를 Dolphin에서 실행합니다. 원하면 다시 RVZ로 바꿔 보관해도 됩니다.

| 항목 | 값 |
| --- | --- |
| 게임 ID | SD9JAF (Rev 0) |
| 원본 ISO 크기 | 4,699,979,776 바이트 |
| **원본 ISO MD5** | `17440f1f75aa987b8ab0eec67e6e121d` |
| 원본 ISO SHA-1 | `378b68b5dbc6ce3847d809da99c286bb582323c6` |
| 원본 ISO SHA-256 | `33ac7cb18ded5789551b0f0dd850595469474b00191e30b1aefdc791e15b5644` |
| 원본 ISO CRC32 | `580bf102` |
| (참고) RVZ로 받은 경우 RVZ MD5 | `d630fa0522e2d2d44f80dcad24fcdaba` |
| xdelta 크기 | 338,783,283 바이트 |
| xdelta SHA-256 | `c69db6bcf6bba132a11ef63f06735fbd8c90bdc8efd03e6ad1381ab104a2c8ed` |
| 결과 ISO 크기 | 4,699,979,776 바이트 |
| 결과 ISO MD5 | `87278bb0e30866f515443a32a2ffa560` |
| 결과 ISO SHA-1 | `109c21f4dc2895e4555d5efd198163848e87fa51` |
| 결과 ISO SHA-256 | `b3f70e4e6a2f14f7d51f53eb3b92dc5a18a01a845f1b81cf06a1bafccc9580b8` |
| 결과 ISO CRC32 | `faa67343` |

## 주의
- 원본에서 만든 **세이브 스테이트**는 쓰지 마세요. 일반 저장 데이터는 원본판과 함께 씁니다.
- 패스워드 자판은 가나를 **한글 발음**으로 보여 줍니다. 일본어로 공개된 패스워드는 [대응표](https://github.com/snake759494/sd-gundam-gashapon-wars-wii-korean-patch/blob/main/docs/PASSWORD.md)를 보고 입력하세요.
- 결과 ISO는 가짜 서명입니다. **실기 Wii에서의 동작은 확인하지 않았습니다.**
- xdelta는 압축하지 않은 형식(`-0`)이라 약 323MB입니다.

## 한글화 내용
- 시나리오·미션 대사와 안내 문장 3,009개, 메뉴·규칙·카드·맵·필드·유닛 설명·무기·도움말 문장 약 1,800개
- 유닛·인물 이름 300개
- 그림 글자 373종(게임 안 540곳): 제목·버튼·말풍선·미션 이름·전투 문구 등을 원본 자리와 크기를 재서 다시 그림
- 오프닝·엔딩 동영상 3편의 한글 자막
- 타이틀: 원본 로고를 가리지 않게 작은 한글 자막 「SD건담 가샤폰 워즈」를 넣음
- 패스워드 자판의 가나를 한글 발음으로 표시
- 글꼴: **나눔스퀘어 네오**

## 그대로 둔 것
- 게임 로고, 저작권 표기, 음성과 음악, 엔딩 스태프의 이름(한자)
- 원래 영어인 글자(`MISSION`, `DAY 1`, `VS` 등)
- Wii 본체 글꼴로 나오는 시스템 오류 안내와 저장 데이터 제목, Wii 메뉴 배너

## 검증 범위
Dolphin에서 자동 조작과 치트를 함께 써서 확인했습니다.
- 시나리오 게임 14개 미션을 모두 시작해 제목·대화·설명을 화면에서 보았고, 미션 1·5·11·14는 클리어 대사까지 확인했습니다. 나머지 미션은 일부 차례까지만 진행했고, 뒤쪽 대사는 파일에서 빠진 글자와 줄 넘침만 점검했습니다.
- v1.1에서는 미션 3을 원본과 나란히 돌려 적 선공, 건탱크 포격, 전투, 다음 날 포격까지 확인했고, 미션 6과 7의 진행 순서도 확인했습니다. 되돌린 카드 2장의 사용 조건은 자료로만 확인했습니다. 나머지 항목은 v1.0까지 확인한 결과이며, v1.1에서 바뀐 것은 위 두 곳뿐입니다.
- 마지막 미션 14를 깨고, 엔딩 동영상을 처음부터 끝까지 확인했습니다. 전투와 점령은 치트를 써서 이겼습니다.
- 캡슐 워즈는 보통 3개 미션과 프리덤 첫 미션, 100문 배틀은 100개 과제의 설명과 일부 전투, 자유 던전·맵 대전·액션 대전은 시작부터 일부 전투와 결과까지, 서바이벌은 패배 결과까지 확인했습니다.
- 유닛 갤러리 136기, 사운드 플레이어 34곡, 도움말 26개, 옵션, 저장·불러오기, 중단 데이터 이어하기, 패스워드 자판, HOME 메뉴를 화면에서 확인했습니다.
- 서바이벌 승리 화면, 벽 표지, 일부 해금 안내문은 화면으로 확인하지 못했습니다.

**사람이 정상 플레이로 처음부터 끝까지 깬 것은 아니며, 실기 동작은 확인하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![모드 선택](docs/images/02_mode.png)<br>모드 선택 | ![싱글 플레이 메뉴](docs/images/03_single.png)<br>싱글 플레이 메뉴 |
| ![시나리오 게임 미션 선택](docs/images/04_select.png)<br>시나리오 게임 미션 선택 | ![대전 상대 소개](docs/images/05_vs.png)<br>대전 상대 소개 |
| ![미션 제목](docs/images/06_c14b.png)<br>미션 제목 | ![시나리오 대화](docs/images/07_d3.png)<br>시나리오 대화 |
| ![감정이 실린 말풍선](docs/images/08_d6.png)<br>감정이 실린 말풍선 | ![맵에서 나오는 안내](docs/images/09_d7.png)<br>맵에서 나오는 안내 |
| ![100문 배틀 과제 선택](docs/images/10_q100.png)<br>100문 배틀 과제 선택 | ![실시간 액션 전투](docs/images/11_battle.png)<br>실시간 액션 전투 |
| ![옵션 메뉴](docs/images/12_option.png)<br>옵션 메뉴 | ![유닛 갤러리](docs/images/13_gallery.png)<br>유닛 갤러리 |
| ![게임 도움말](docs/images/14_help.png)<br>게임 도움말 | ![엔딩](docs/images/15_ending.png)<br>엔딩 |

일부 화면은 확인용 치트와 자동 조작으로 띄운 것이라 수치가 실제 진행과 다를 수 있습니다.

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/PASSWORD.md](docs/PASSWORD.md) — 패스워드 자판 대응표
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 빌드 과정
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
