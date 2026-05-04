# HXAIB-XGB Career Guidance System

He thong du doan nhom nganh nghe co giai thich theo kien truc 5 lop trong `docs/`.

- `ai/`: package train/inference XGBoost va artifact versioned.
- `backend/`: FastAPI modular monolith, route -> service -> DB -> AI adapter.
- `frontend/`: React + TypeScript + Vite, render survey tu schema backend.
- `infra/`: PostgreSQL/Adminer local.

## Chay bang Docker Compose

```powershell
docker compose up --build
```

Sau khi container chay:

- Frontend: `http://localhost:5173`
- Backend health: `http://127.0.0.1:8000/health`
- API docs: `http://127.0.0.1:8000/docs`

Bat them Adminer:

```powershell
docker compose --profile tools up --build
```

Adminer: `http://localhost:5050`

- System: `PostgreSQL`
- Server: `postgres`
- Username: `career`
- Password: `career_dev`
- Database: `career_guidance`

## Chay backend local

```powershell
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend local mac dinh dung SQLite `data/career_guidance.db`. Docker Compose dung PostgreSQL qua `DATABASE_URL`.

## Chay frontend local

```powershell
cd frontend
npm install
npm run dev
```

Truy cap `http://localhost:5173`.

## Tai khoan demo

| Role | Email | Password |
| --- | --- | --- |
| student | `student@example.com` | `student123` |
| counselor | `counselor@example.com` | `counselor123` |
| admin | `admin@example.com` | `admin123` |

## API chinh

- `POST /api/v1/auth/login`
- `GET /api/v1/survey-templates/active`
- `POST /api/v1/predictions`
- `GET /api/v1/predictions/{prediction_id}`
- `POST /api/v1/recommendations`
- `GET /api/v1/admin/model-versions`

## Artifact dang dung

- Model: `xgb_extended_best_v2`
- Artifact: `ai/artifacts/xgb_extended_best_v2/pipeline.joblib`
- Feature set: `notebook_top_45_v1`

Ket qua model la cong cu ho tro tu van, khong phai ket luan tuyet doi.
