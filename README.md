# insider-watch-backend

Insider Watch(내부자 이상행위 탐지 시스템)의 백엔드예요.
FastAPI + PostgreSQL로 만들고, Docker Compose로 한 번에 실행해요.

## 1. 준비물

| 프로그램 | 용도 | 확인 명령 |
|---|---|---|
| Git | 저장소 받기 | `git --version` |
| Docker Desktop | 서버와 DB 실행 (Docker Compose 포함) | `docker compose version` |

Python은 컴퓨터에 따로 설치하지 않아도 돼요. Docker 안에서 Python 3.12로 실행돼요.

## 2. 저장소 받기

```bash
git clone https://github.com/iam6ukk/insider-watch-backend.git
cd insider-watch-backend
git checkout dev
```

작업은 `dev` 브랜치를 기준으로 해요.

## 3. 환경 변수 파일(.env) 만들기

`.env`는 DB 비밀번호 같은 값을 담는 파일이에요. 깃허브에는 올리지 않아요.

```bash
cp .env.example .env
```

`.env`를 열어 4개 값을 채워요. 아래는 **내 컴퓨터에서만 쓰는 예시 값**이에요.

```env
POSTGRES_USER=insider
POSTGRES_PASSWORD=change-me-local
POSTGRES_DB=insider_watch
DATABASE_URL=postgresql+psycopg://insider:change-me-local@db:5432/insider_watch
```

- `DATABASE_URL`의 사용자, 비밀번호, DB 이름은 위 세 값과 같아야 해요.
- 주소의 `db`는 docker-compose 안의 DB 이름이에요. `localhost`로 바꾸지 않아요.

## 4. 실행하기

```bash
docker compose up -d
```

DB가 먼저 켜지고, 준비가 끝나면 API 서버가 켜져요.

## 5. 잘 켜졌는지 확인하기

| 주소 | 정상일 때 |
|---|---|
| http://localhost:8000/health | `{"status":"ok","database":"ok"}` |
| http://localhost:8000/docs | API 문서 화면 |

## 6. 자주 쓰는 명령

| 하고 싶은 일 | 명령 |
|---|---|
| 상태 보기 | `docker compose ps` |
| 서버 로그 보기 | `docker compose logs -f api` |
| 끄기 | `docker compose down` |
| 코드 바꾼 뒤 다시 켜기 | `docker compose up -d --build` |
| DB까지 완전히 지우고 처음부터 | `docker compose down -v` |

## 7. 문제가 생기면

| 증상 | 확인할 것 |
|---|---|
| `/health`가 `"database":"unreachable"` | `.env`의 4개 값이 서로 맞는지, `DATABASE_URL` 주소가 `@db:5432`인지 |
| `port is already allocated` | 8000번을 다른 프로그램이 쓰고 있어요. 그 프로그램을 끄고 다시 실행해요 |
| 비밀번호를 바꿨는데 DB 접속이 안 됨 | DB는 처음 만든 비밀번호를 기억해요. `docker compose down -v` 후 다시 실행해요 (DB 데이터가 지워져요) |
| `docker: command not found` | Docker Desktop을 설치하고 실행했는지 확인해요 |

## 8. 폴더 구성 (지금)

```
.
├── app/main.py              # 서버 시작점, /health 주소
├── docs/AGENTS.md           # 팀 공통 규칙 (코드·협업)
├── .github/workflows/ci.yml # PR을 올리면 자동 검사
├── Dockerfile               # API 서버 이미지
├── docker-compose.yml       # API + PostgreSQL 함께 실행
├── requirements.txt         # 파이썬 패키지 목록
├── .env.example             # 환경 변수 이름 (값은 비어 있음)
└── .gitignore
```

## 9. 작업 규칙

코드를 쓰기 전에 [docs/AGENTS.md](docs/AGENTS.md)를 꼭 읽어요.

- `dev`에서 브랜치를 만들고, PR도 `dev`로 보내요.
- `main`과 `dev`에 직접 push하지 않아요.
- PR을 올리면 GitHub Actions가 서버와 DB를 띄워 `/health`를 자동으로 확인해요.
