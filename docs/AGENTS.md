# Insider Watch 백엔드 규칙 (AGENTS.md)

이 파일은 팀원 6명과 각자의 AI 코딩 도구가 함께 읽는 규칙이에요. 코드를 쓰기 전에 먼저 읽어요.
저장소: `iam6ukk/insider-watch-backend` · 스택: Python, FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, pytest

## 기준 자료
- 요구사항: 팀 구글 문서 "1. 요구사항 도출" (2일차, 2026-12-31). 자료끼리 다르면 이 절을 따라요.
- DB: v5 DB 문서 (요구사항 도출 기준)
- 테스트: "INSIDER WATCH 테스트 케이스와 시나리오" PDF
- 사내 페이지(로그를 만드는 쪽)는 별도 프로젝트예요. 이 저장소에 넣지 않아요.

## 담당
| 담당 | 맡는 일 | 주로 고치는 파일 |
|---|---|---|
| BE1 기반·인증 | 설정, DB 연결, 로그인·토큰, 역할 확인, Alembic | `core/`, `db/`, `routers/auth.py`, `routers/users.py` |
| BE2 로그 수집 | 로그 가져오기, 직원·서버·자료, 로그 조회 | `routers/logs.py`, `routers/employees.py`, `services/log_service.py` |
| BE3 탐지 엔진 | 규칙 판정, 점수, 규칙 관리 | `services/detection/`, `routers/rules.py` |
| BE4 경보·대시보드 | 상태 변경·처리 이력, 담당자 배정, 통계 | `routers/anomalies.py`, `routers/dashboard.py`, 관련 services |

남의 담당 파일을 고쳐야 하면 PR 본문 "확인 부탁"에 적어요.

## 코드 규칙

### 폴더 구조
```
app/
├── main.py          # 앱 시작, 라우터 연결
├── core/            # config.py, security.py, deps.py
├── db/              # session.py, base.py
├── models/          # DB 테이블 (파일 하나에 테이블 하나)
├── schemas/         # 요청·응답 모양 (models와 같은 파일 이름)
├── routers/         # API 주소만. 로직은 넣지 않아요
└── services/        # 실제 처리 로직
    └── detection/   # engine.py, account.py, access.py, admin.py, data.py, scoring.py
alembic/versions/    # DB 변경 기록
scripts/seed.py      # 모의 데이터
tests/               # 테스트
```
- 역할 나누기: `routers`는 요청을 받고 응답만 해요. 계산과 DB 처리는 `services`에서 해요.
- 새 파일은 위 폴더 중 맞는 곳에 넣어요. 새 폴더를 만들려면 PR에 이유를 적어요.

### 이름
| 대상 | 규칙 | 예시 |
|---|---|---|
| 파일·함수·변수 | 소문자 + `_` | `log_service.py`, `get_anomaly()` |
| 클래스 | 단어 첫 글자 대문자 | `ActivityLog`, `AnomalyRead` |
| DB 테이블·컬럼 | v5 DB 문서의 이름 그대로 | `activity_logs`, `occurred_at` |
| action 값 | 대문자 + `_`, v5 로그 구조의 값만 | `LOGIN`, `FILE_DOWNLOAD` |
| 탐지 규칙 코드 | 분류 3글자 + `-` + 두 자리 | `ACC-01`, `PRM-02`, `ADM-03`, `EXF-04` |
| 상수 | 대문자 + `_` | `MAX_PAGE_SIZE` |

### API
- 주소는 복수형 명사, 소문자: `/logs`, `/anomalies`, `/rules`, `/employees`, `/dashboard`
- 동작은 HTTP 메서드로 나타내요: 조회 `GET`, 만들기 `POST`, 일부 수정 `PATCH`, 삭제 `DELETE`
- 요청과 응답은 반드시 `schemas/`의 Pydantic 모델로 정해요. DB 모델을 그대로 돌려주지 않아요(비밀번호 해시가 새지 않게).
- 목록 API는 `page`, `size`로 나눠서 줘요.
- 시각은 시간대가 붙은 ISO 8601 형식으로 주고받아요. 예: `2026-12-31T02:16:00+09:00`

### 에러 번호
| 번호 | 언제 |
|---|---|
| 400 | 요청 값이 잘못됨 |
| 401 | 로그인하지 않았거나 토큰이 만료됨 |
| 403 | 로그인은 했지만 권한이 없음 (예: 관제요원이 규칙 수정) |
| 404 | 찾는 것이 없음 |
| 409 | 이미 다른 사람이 처리함 (예: 담당자 중복 배정) |
| 422 | 요청 모양이 schemas와 다름 (FastAPI가 자동으로 줘요) |

에러 응답은 FastAPI 기본 모양 `{"detail": "설명"}`을 써요.

### 권한
- 역할은 `ADMIN`(관리자)과 `AGENT`(관제요원) 두 가지예요.
- 권한 검사는 `core/deps.py`의 의존성 함수로만 해요. 라우터마다 직접 if문으로 검사하지 않아요.
- 규칙 수정은 ADMIN만 할 수 있어요.

### DB
- 테이블을 바꾸면 Alembic 마이그레이션 파일을 같이 올려요. DB를 손으로 고치지 않아요.
- 담당자 배정처럼 동시에 누를 수 있는 일은 "비어 있을 때만 저장"을 UPDATE 한 번으로 처리해요(먼저 조회하고 나중에 저장하지 않아요).

### 비밀값
- 비밀번호, 토큰, DB 접속 정보는 `.env`에만 두고 `core/config.py`로 읽어요.
- `.env`는 커밋하지 않아요. 새 값이 생기면 이름만 `.env.example`에 추가해요.
- 예시 데이터는 모의 데이터만 써요. IP는 `192.0.2.x`, `203.0.113.x`, `10.x`만 써요.

## 테스트
- 실행: `pytest`
- 파일 이름은 테스트 PDF의 이름을 따라요:
  `test_auth.py`, `test_logs_api.py`, `test_detection_account.py`, `test_detection_access.py`, `test_detection_admin.py`, `test_detection_data.py`, `test_rules.py`, `test_anomalies.py`
- 탐지 규칙 하나에 테스트 2개를 만들어요: 정상 로그면 이상행위 0건, 이상 로그면 1건.
- 로그의 시각은 테스트 안에서 직접 정해서 보내요. 그래야 낮에 돌려도 23시 접속을 확인할 수 있어요.
- 테스트마다 DB를 비워요(`tests/conftest.py`에서 처리).
- 기능을 만들 때 해당 TC 테스트를 같이 통과시켜요. 테스트가 실패한 채로 PR을 올리지 않아요.

## 협업 규칙

### 기본 흐름
pull → 브랜치 → 작업·커밋 → push → PR(dev로) → (Weo0o0 리뷰·merge)

- `pull`: 깃허브의 최신 dev를 내 컴퓨터로 받아요.
- `push`: 내 브랜치를 깃허브로 올려요.
- `PR`: "내 브랜치를 dev에 합쳐 주세요"라는 요청이에요.
- 작업 브랜치는 `dev`에서 만들고, PR도 `dev`로 보내요. `main`은 완성된 것만 옮기는 곳이에요.
- `main`과 `dev`에 직접 push하지 않아요.
- **merge는 Weo0o0만 해요.** 다른 팀원과 AI 도구는 PR까지만 올려요.
- force-push, 이미 push한 커밋의 rebase는 하지 않아요.

### 브랜치 이름
`<종류>/<담당>-<내용>` 형식이에요. 영어 소문자와 `-`만 써요.

| 종류 | 언제 | 예시 |
|---|---|---|
| feat | 새 기능 | `feat/be3-detection-account` |
| fix | 버그 수정 | `fix/fe2-anomaly-status-badge` |
| test | 테스트만 추가·수정 | `test/be4-assign-409` |
| docs | 문서만 수정 | `docs/be1-readme-setup` |
| refactor | 동작은 같고 코드 정리 | `refactor/be2-log-service` |

담당 표기: `be1`~`be4`, `fe1`~`fe2`.

### 커밋 메시지
`<종류>: <무엇을 했는지 한국어 한 줄>`
- 예: `feat: 심야·새벽 접속 규칙(ACC-01) 판정 추가`
- 예: `test: 담당자 중복 배정 409 테스트 추가`
- 한 커밋에는 한 가지 일만 담아요.

### "PR 진행해"라고 하면 (AI 도구용)
팀원이 AI 도구에게 "PR 진행해"라고 하면 아래 순서로 진행하고, **7번에서 반드시 멈춰요.**

1. `git checkout dev` 후 `git pull`로 최신 dev를 받아요.
2. 작업 브랜치가 없으면 위 "브랜치 이름" 규칙으로 만들어요. 있으면 그 브랜치로 옮기고 최신 dev를 합쳐요.
3. 테스트를 돌려요(아래 "테스트" 절의 명령). **실패하면 여기서 멈추고** 실패한 테스트 이름과 이유를 알려요.
4. 위 "커밋 메시지" 형식으로 커밋해요. `.env`, 비밀값, 빌드 결과물은 커밋하지 않아요.
5. `git push -u origin <브랜치>`로 올려요.
6. `dev`로 가는 PR을 열어요. 제목은 커밋 메시지 형식, 본문에는 아래 PR 양식을 채워요.
7. **멈춰요.** merge하지 않아요. PR 주소를 알려 주고 끝내요.

### PR 양식
```
## 무엇을 바꿨나요
- 

## 관련 항목
- 요구사항: (예: DR-01, ER-05)
- 테스트 케이스: (예: TC-01)

## 테스트 결과
- 실행한 명령:
- 결과: (통과 n개 / 실패 0개)

## 확인 부탁
- 
```

### merge 뒤
Weo0o0이 merge하면 봇이 맥미니 Orca AI 에이전트로 최신 dev를 받아 전체 테스트를 돌리고, 오류가 있으면 Weo0o0에게 알려요.
