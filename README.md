# ☕ 포근원두 - 원두 쇼핑몰 (Flask)

파스텔 톤의 작은 원두(커피빈) 쇼핑몰입니다.
관리자가 원두를 등록(이름/산지/로스팅/가격/사진)하면, 방문자는 메인 페이지에서 카드 형태로 둘러볼 수 있어요.

## 폴더 구조

```
coffee_shop/
├── app.py                  # Flask 메인 앱 (라우트, DB 로직)
├── requirements.txt        # 필요 패키지
├── vercel.json             # Vercel 배포 설정
├── api/
│   └── index.py            # Vercel 서버리스용 진입점 (app.py를 그대로 불러옴)
├── templates/               # Jinja2 HTML 템플릿
│   ├── base.html
│   ├── index.html           # 메인 목록
│   ├── product_detail.html  # 상품 상세
│   ├── login.html           # 관리자 로그인
│   ├── admin.html           # 관리자 대시보드
│   └── add_product.html     # 원두 등록 폼
└── static/
    ├── css/style.css        # 파스텔 톤 디자인
    └── uploads/             # 업로드된 원두 사진 저장 폴더
```

## 1. 로컬에서 실행하기

```bash
# 1) 가상환경 생성 (선택)
python -m venv venv
source venv/bin/activate   # Windows는 venv\Scripts\activate

# 2) 패키지 설치
pip install -r requirements.txt

# 3) 실행
python app.py
```

브라우저에서 `http://localhost:5000` 접속하면 메인 페이지가 보입니다.

- 관리자 로그인: 우측 상단 **관리자 로그인** 클릭
  - 기본 아이디: `admin`
  - 기본 비밀번호: `admin1234`
  - (꼭 아래 환경변수로 바꿔서 사용하세요!)

## 2. 관리자 계정 / 시크릿 키 바꾸기

기본값은 코드 안에 적혀있지만, 운영 시에는 환경변수로 덮어쓰는 걸 권장해요.

```bash
export SECRET_KEY="원하는-랜덤-문자열"
export ADMIN_USERNAME="원하는 아이디"
export ADMIN_PASSWORD="원하는 비밀번호"
```

## 3. GitHub에 올리기

```bash
cd coffee_shop
git init
git add .
git commit -m "원두 쇼핑몰 초기 커밋"
git branch -M main
git remote add origin <본인의 GitHub 저장소 URL>
git push -u origin main
```

`.gitignore`에 의해 `coffee.db`(데이터베이스 파일)와 업로드된 이미지는 같이 올라가지 않습니다.
(레포에는 코드만, 실제 데이터는 서버에서 새로 생성됩니다.)

## 4. Vercel로 배포하기 — 꼭 읽어주세요 ⚠️

Vercel CLI나 GitHub 연동으로 그대로 배포는 가능하지만, **Vercel은 서버리스 환경**이라
일반 서버(예: 직접 운영하는 PC, AWS, Railway, Render 등)와 중요한 차이가 있어요.

- **SQLite 파일(`coffee.db`)과 업로드된 이미지가 요청이 끝나면 사라질 수 있어요.**
  서버리스 함수는 매 요청마다 새로 켜질 수 있고, 파일시스템이 영구 저장되지 않기 때문입니다.
  → 데모/포트폴리오용으로는 충분하지만, **실제 상품 데이터가 계속 쌓여야 하는 서비스**라면
  Vercel 대신 Railway, Render, PythonAnywhere처럼 디스크가 유지되는 곳을 쓰거나,
  DB는 Supabase/PlanetScale 같은 외부 DB로, 이미지는 Cloudinary/S3 같은 외부 스토리지로
  옮기는 걸 추천해요.

그래도 일단 배포해보고 싶다면:

```bash
npm install -g vercel
cd coffee_shop
vercel
```

또는 GitHub 저장소를 Vercel 대시보드에서 Import 하면 `vercel.json` 설정을 그대로 인식합니다.

## 5. 디자인 포인트

- 팔레트: 크림 배경 + 라떼 브라운 + 파스텔 핑크(blush) 포인트
- 폰트: 제목은 손글씨 느낌의 'Jua', 본문은 'Noto Sans KR'
- 시그니처 요소: 히어로 영역의 커피잔 위로 올라가는 김(steam) 애니메이션
- 원두 로스팅 단계는 🫘 모양 뱃지로 표시 (라이트/미디엄/다크)

## 6. 알아두면 좋은 점 (이전 프로젝트에서 자주 겪었던 문제 미리 방지)

- `init_db()`를 **모듈이 로드되는 시점**에 바로 실행해서, `flask run`으로 켜도
  `no such table` 오류가 나지 않도록 했어요.
- 업로드된 파일은 원본 파일명(한글 포함) 대신 `uuid` 기반의 영문 파일명으로 저장해서,
  한글 파일명 때문에 발생하는 500 에러를 막았어요.
