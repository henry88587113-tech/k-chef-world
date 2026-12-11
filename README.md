# 🍳 K-Chef Kitchen — K-셰프 키친 v3

설명을 읽지 않아도 손이 먼저 움직이는 **초직관 글로벌 요리 게임**.
쿠킹마마 · 토카 키친 스타일의 한 화면 집중 UX + 기울여 붓기(Hold-to-Pour) + 다국어(EN/KO/JA/ES) + 요리 시간 알림.

- **라이브(웹앱 · PWA)**: https://henry88587113-tech.github.io/k-chef-world/
- **앱 안 미니앱**: `K-셰프 키친` (id `fd6a5039-2897-4ade-996e-653cc74b668e`)

## 무엇이 들어있나

| 요리 | 단계 수 | 핵심 인터랙션 |
|---|---|---|
| 김치찌개 Kimchi Stew | 11 | 기름 붓기 → 김치·돼지고기 볶기 → 물·고춧가루·간장 → 두부·대파 |
| 떡볶이 Tteokbokki | 10 | 물 → 고추장·설탕 → 떡·어묵 → 졸이기 → 대파 |
| 비빔밥 Bibimbap | 12 | 당근·시금치 볶기 → 계란 프라이 → 밥 위에 올리고 고추장 → 비비기 |
| 불고기 Bulgogi | 12 | 양념장(간장·설탕·배즙·마늘) → 재우기 → 센 불에 볶기 |
| 김밥 Kimbap | 6 | 김 → 밥 펴기 → 속재료 → **손으로 돌돌 말기** → 썰기 (못생긴 김밥 코믹 판정) |
| 치즈 라면 Cheese Ramen | 9 | 물 끓이기 → 면·스프 → 계란·치즈 |
| 길거리 토스트 Street Toast | 13 | 계란물 → 버터에 굽기 → **접시에서 설탕·케첩 지그재그 → 뚜껑 빵** |

### 초직관 UX 규칙
- **Hold-to-Pour**: 병/스푼을 꾹 누르면 줄줄 붓고 게이지가 차오른다. 초록 구간에서 손을 떼면 `Perfect!`, 넘치면 짜다/맵다 코믹 리액션.
- **Drag + Tap 이중 조작**: 끌어다 넣기·쓱썰기·돌돌 말기가 기본이지만, 반짝이는 대상은 **그냥 탭해도** 자동으로 동작한다(막히는 유저 0명).
- **한 화면 집중**: 지금 필요한 재료 1~2개만 독(dock)에 뜨고, 점선 화살표 + 움직이는 손가락 고스트가 재료 → 그릇 경로를 안내한다.
- **코믹 시식 아바타**: S등급 극찬, 짜다/맵다/탔다/못생긴 김밥 리액션 + Web Audio 효과음 + 다국어 TTS.
- **4개 언어 100%**: EN(기본) / KO / JA / ES — UI·레시피·아바타 대사·음성 전부.
- **요리 시간 알림**: 점심 12:00 · 저녁 18:30 · 커스텀 시간, 알림 권한 요청, **테스트 알림** 버튼, 앱 안 셰프 팝업.

## 저장소 구조

```
index.html                 단일 파일 앱(빌드 산출물, 오프라인 동작)
manifest.webmanifest       PWA 매니페스트
sw.js                      서비스워커(오프라인 캐시 + 알림 예약)
icon-192/512, maskable     앱 아이콘
capacitor.config.json      Google Play / App Store 패키징 설정
package.json               Capacitor 스크립트와 의존성
APP_STORE_GUIDE.md         스토어 등록 단계별 가이드(한국어)
www/                       Capacitor webDir 사본
```

원본 소스는 `work/kchef3/src/`(head/body/i18n/art/data/app/game)이며 `sh build.sh`로 단일 HTML을 다시 만든다.

## 로컬 실행

```bash
python3 -m http.server 8080
# http://localhost:8080/
```
서비스워커·알림은 `https` 또는 `localhost`에서만 동작한다.

## 알림이 동작하는 범위(정직한 안내)
- **앱을 켜둔 동안**: 인앱 셰프 팝업 + 예약된 OS 알림이 확실히 동작.
- **설치형 PWA(Android Chrome)**: 서비스워커 + Periodic Background Sync가 지원되면 닫아도 알림 가능(브라우저 정책에 따라 제한).
- **iOS Safari**: 16.4+ 홈 화면 추가 시 웹 푸시 알림 지원, 예약은 앱을 열 때 갱신.
- **네이티브 앱(Capacitor)**: `@capacitor/local-notifications`로 매일 반복 예약 — WebView에서는 웹 Notification API가 없으므로 이 경로를 사용한다(코드에 연결됨).

## 검증
`work/kchef3/playall.py`(7개 요리 전체 완주), `gestures.py`(쓱썰기·길게 붓기·드래그 담기·넘침 리액션), `gesture_kimbap.py`(돌돌 말기·썰기) — 헤드리스 Chromium으로 콘솔 에러 0건 확인.
