# K-Chef Kitchen — 앱스토어(Google Play / App Store) 등록 준비 가이드

이 문서는 성헌님이 **개발자 계정만 준비하면 바로 빌드**할 수 있도록 만든 체크리스트입니다.
웹앱(PWA)은 이미 라이브이고, 이 저장소에는 **Capacitor 껍데기 설정**이 들어 있어 `npx cap` 명령만 실행하면 네이티브 프로젝트가 생성됩니다.

---

## 0. 준비물과 비용

| 항목 | 필요한 것 | 비용 / 비고 |
|---|---|---|
| Google Play | Google Play 개발자 계정 | **$25 (1회)** — play.google.com/console |
| App Store | Apple Developer Program | **$99 / 년** — developer.apple.com |
| Android 빌드 | Node.js 18+ , Android Studio (Windows/Mac) | 무료 |
| iOS 빌드 | **Mac + Xcode 15+** (필수) | 무료 (Mac 하드웨어 필요) |
| 서명 키 | Android keystore (아래 명령으로 생성) | 무료 |

이 PC(윈도우/맥)에 Node.js만 깔면 Android까지는 지금 바로 만들 수 있습니다. iOS는 Mac에서만 가능합니다.

---

## 1. 한 번에 실행하는 명령

```bash
# 저장소 폴더에서
npm install

npx cap add android        # android/ 폴더 생성
npx cap add ios            # ios/ 폴더 생성 (Mac의 Xcode에서만)

npm run sync               # www/ 를 네이티브 프로젝트로 복사
```

> `www/` 안에는 최신 `index.html`·`sw.js`·아이콘이 들어 있습니다.
> 앱을 수정하면 `npm run build`(단일 HTML 재생성) 후 `npm run sync`만 다시 하면 됩니다.

### Android 실행/빌드

```bash
npx cap open android       # Android Studio 열림 → 에뮬레이터/실기기 Run
npm run apk                # 디버그 APK
npm run aab                # 출시용 AAB (서명 설정 후)
```

### iOS 실행/빌드

```bash
npx cap open ios           # Xcode 열림 → Signing & Capabilities에서 팀 선택 → Run
# 배포: Product > Archive > Distribute App > App Store Connect
```

---

## 2. 앱 정보(이미 설정됨)

`capacitor.config.json`

```json
{ "appId": "com.kchefkitchen.app", "appName": "K-Chef Kitchen", "webDir": "www" }
```

- `appId`는 스토어에 한 번 올리면 바꿀 수 없습니다. 원하면 지금 `com.henry88587113.kchef` 등으로 바꾸세요.
- 앱 이름은 `K-Chef Kitchen` (한국 스토어 노출명은 `K-셰프 키친`으로 따로 설정 가능).

---

## 3. 알림(요리 시간 알림) — 네이티브 설정

웹에서는 서비스워커 알림을 쓰지만, **네이티브 WebView에는 웹 Notification API가 없습니다.** 그래서 `@capacitor/local-notifications`를 사용하도록 코드에 이미 연결해 두었습니다(`armNative()`):
- 앱 실행/설정 변경 시 점심·저녁 시간을 **매일 반복 예약**
- 알림을 누르면 앱이 열립니다.

### Android 추가 설정
1. `android/app/src/main/AndroidManifest.xml`에 권한 추가:
   ```xml
   <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
   <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
   ```
2. Android 13+ 에서는 첫 실행 시 알림 권한 요청 팝업이 뜹니다(플러그인이 처리).
3. 작은 아이콘: `android/app/src/main/res/drawable/ic_stat_chef.png` (흰색 단색 24dp 권장). 없으면 기본 아이콘이 뜹니다.

### iOS 추가 설정
1. Xcode > Signing & Capabilities > **+ Capability > Push Notifications** (로컬 알림만 쓰면 필수는 아님).
2. `Info.plist`에 `NSUserNotificationUsageDescription`은 필요 없고, 첫 예약 시 권한 팝업이 뜹니다.

---

## 4. 아이콘 · 스플래시

- 아이콘: 저장소의 `icon-512.png`(1024로 확대 권장) 사용.
  - Android: Android Studio > `res/mipmap` 마우스 오른쪽 > New > Image Asset.
  - iOS: Xcode > Assets.xcassets > AppIcon (1024×1024, 알파 없이).
- 스플래시: `@capacitor/splash-screen` 추가 후 배경 `#f7ecdb`.
- 이미 maskable 아이콘(`icon-maskable-512.png`)이 있어 Android 적응형 아이콘에 바로 쓸 수 있습니다.

---

## 5. 서명과 업로드

### Android AAB
```bash
keytool -genkey -v -keystore kchef-release.keystore -alias kchef \
  -keyalg RSA -keysize 2048 -validity 10000
```
`android/key.properties` 생성:
```properties
storeFile=../kchef-release.keystore
storePassword=********
keyAlias=kchef
keyPassword=********
```
`android/app/build.gradle`의 `signingConfigs`에 연결한 뒤 `npm run aab` → `android/app/build/outputs/bundle/release/app-release.aab` 업로드.
> keystore 파일과 비밀번호는 절대 저장소에 커밋하지 마세요(.gitignore에 포함됨).

### iOS
App Store Connect에서 앱 생성 → Xcode Archive → 업로드 → TestFlight 테스트 → 심사 제출.

---

## 6. 스토어 등록 문구(복사해서 사용)

**제목(30자)**: `K-Chef Kitchen: Korean Cook`
**부제(30자)**: `Hold, pour, sizzle & taste`

**짧은 설명(Android 80자)**
> Hold to pour, chop and roll seven Korean classics. No reading — just cook.

**긴 설명(EN)**
> Cook with your hands, not with instructions.
> K-Chef Kitchen turns seven Korean favourites — kimchi stew, tteokbokki, bibimbap, bulgogi, kimbap, cheese ramen and street toast — into one-tap, one-gesture cooking.
> • Hold to pour: release in the green zone for a perfect pour
> • Swipe to chop, roll kimbap with your finger, flip at the golden moment
> • Comic chef reactions when you oversalt, burn it, or roll an ugly kimbap
> • English, Korean, Japanese and Spanish — every word, every voice
> • Daily cooking reminder at lunch and dinner
> • Works offline, installs to your home screen

**긴 설명(KO)**
> 설명서 없이 손으로 하는 요리 게임.
> 김치찌개, 떡볶이, 비빔밥, 불고기, 김밥, 치즈라면, 길거리 토스트까지 한국 인기 요리 7가지.
> • 꾹 눌러 붓고 초록 구간에서 놓으면 딱 좋아요
> • 쓱쓱 썰고, 손가락으로 김밥을 돌돌 말고, 노릇해질 때 뒤집기
> • 짜게 넣거나 태우거나 김밥이 터지면 코믹 리액션
> • 영어·한국어·일본어·스페인어 100% 지원
> • 점심·저녁 요리 시간 알림
> • 오프라인 동작, 홈 화면 설치

**키워드**: cooking game, korean food, kimbap, kimchi, tteokbokki, kids cooking, cooking mama, recipe game

---

## 7. 심사 전 체크리스트

- [ ] 앱 아이콘·스플래시 적용(기본 Capacitor 아이콘 그대로면 반려 위험)
- [ ] Android 13+ 알림 권한 팝업 문구 확인
- [ ] iOS: `WKWebView`만 있는 앱은 Apple 4.2(미니멈 기능성)로 반려될 수 있음 → **로컬 알림 + 오프라인 + 홈화면 설치**로 네이티브 기능을 갖추고, 심사 노트에 "cooking game with daily local notifications, fully offline" 기재
- [ ] 개인정보처리방침 URL 준비 (수집하는 개인정보 없음, 알림 권한만 사용 — 아래 문구 사용 가능)
- [ ] 스크린샷: iPhone 6.7"/6.5", iPad(선택), Android 폰/태블릿
- [ ] 콘텐츠 등급: 만 3세 이상(폭력·광고 없음), 인앱결제 없음
- [ ] 테스트 계정 불필요(로그인 없음)
- [ ] 실기기에서 알림이 실제로 오는지 1회 확인

**개인정보처리방침 초안**
> K-Chef Kitchen does not collect, store or share personal data. Game progress and reminder times are stored only on your device. Notification permission is used solely to send the cooking reminders you set. Contact: henry88587113@gmail.com

---

## 8. 지금 상태 요약

| 항목 | 상태 |
|---|---|
| 웹앱/PWA 라이브 | ✅ https://henry88587113-tech.github.io/k-chef-world/ |
| 오프라인 동작 | ✅ 서비스워커 캐시 |
| 웹 알림(앱 열림/설치형) | ✅ 테스트 알림 버튼으로 확인 가능 |
| Capacitor 설정 | ✅ `capacitor.config.json`, `package.json`, `www/` |
| 네이티브 알림 코드 | ✅ `LocalNotifications` 연결(플러그인 설치 후 동작) |
| 남은 일 | 개발자 계정 결제 → `npm install` → `npx cap add android/ios` → 아이콘 교체 → 빌드/서명 → 스토어 등록 |
