# AI Recruitment Agent – Phase 1 Backend

FastAPI + asynchronous MongoDB backend with JWT authentication, team roles and job management.

## Requirements
- Python 3.11+
- MongoDB (your existing instance or MongoDB Atlas)
- A React frontend can connect to this API later.

## 1. Create a virtual environment

### Windows PowerShell
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 2. Configure MongoDB
Edit `.env` and set `MONGO_URL` to the existing MongoDB connection string and `DATABASE_NAME` to the database you want this application to use.

For MongoDB Atlas, use the Atlas connection URI. Ensure the cloud host is allowed in Atlas Network Access and use a dedicated database user with least-privilege permissions. Do not commit `.env`.

## 3. Generate a strong secret
Generate a random secret of at least 32 characters and put it in `SECRET_KEY`.
Example:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## 4. Create the first admin
Set `BOOTSTRAP_ADMIN_EMAIL` in `.env`, then run:
```bash
python -m scripts.create_admin
```
If `BOOTSTRAP_ADMIN_PASSWORD` is not set, the script securely prompts for it. Use a unique password with at least 12 characters.

## 5. Run the API
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## 6. First API workflow
1. `POST /api/v1/auth/login` with email and password.
2. Copy `access_token`.
3. Click **Authorize** in Swagger and paste the raw `access_token` value (do not include the `Bearer ` prefix; Swagger adds it automatically).
4. `POST /api/v1/auth/users` to create HR Manager / Recruiter accounts (admin only).
5. `POST /api/v1/jobs` to create a job.
6. `GET /api/v1/jobs` to list jobs.

Example login body:
```json
{"email":"admin@yourcompany.com","password":"your-admin-password"}
```

Example create-job body:
```json
{
  "title": "Python Data Engineer",
  "department": "Engineering",
  "location": "Hyderabad",
  "work_mode": "hybrid",
  "employment_type": "permanent",
  "experience_min_years": 6,
  "experience_max_years": 9,
  "currency": "INR",
  "description": "Build and maintain Python data pipelines, integrate APIs, and optimize SQL workloads for production systems.",
  "must_have_skills": ["Python", "SQL", "Pandas"],
  "good_to_have_skills": ["Alteryx", "NumPy"],
  "notice_period": "Immediate",
  "openings": 3,
  "status": "open"
}
```

## Roles and permissions
- `admin`: create users, view users, create jobs, view jobs, update/archive jobs.
- `hr_manager`: view users, create jobs, view jobs, update/archive jobs.
- `recruiter`: create and view jobs; cannot update/archive jobs or create users.

## Live deployment
- API Base URL: https://ai-recruitment-agent-api-pup7.onrender.com
- Swagger Docs: https://ai-recruitment-agent-api-pup7.onrender.com/docs
- Health Check: https://ai-recruitment-agent-api-pup7.onrender.com/health
- OpenAPI Schema: https://ai-recruitment-agent-api-pup7.onrender.com/openapi.json

## API routes
- `GET /` (API status and docs link)
- `GET /health`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/users` (admin)
- `GET /api/v1/auth/users` (admin, HR manager)
- `POST /api/v1/jobs`
- `GET /api/v1/jobs` (`status` validated against `draft`, `open`, `on_hold`, `closed`, `archived`)
- `GET /api/v1/jobs/{job_id}`
- `PATCH /api/v1/jobs/{job_id}` (admin, HR manager)
- `POST /api/v1/jobs/{job_id}/archive` (admin, HR manager)

## Cloud deployment checklist
- Set all environment variables in your hosting provider's secret manager.
- Use a managed MongoDB deployment or secure private network connection.
- Restrict CORS to the exact production React origin.
- Terminate HTTPS at the hosting provider/load balancer.
- Use a non-root container user and pin dependency versions after testing.
- Add monitoring, backups, rate limiting and centralized logs.
- Configure MongoDB least-privilege access and network allowlisting.
- Never expose MongoDB credentials or JWT secret to React.

## Phase 1 limitations
This phase does not yet include resume uploads, resume parsing, AI scoring, candidate records, interview scheduling or email integrations. Those will be added in later phases.
