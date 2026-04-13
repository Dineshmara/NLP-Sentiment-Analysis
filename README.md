## Project Structure

```text
nlp-sentiment/
  backend/    # FastAPI + ML pipeline
  frontend/   # React + Vite client
```

## Local Development

### Backend

Run the backend from the project root:

```bash
cd /Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment
source backend/venv/bin/activate
uvicorn backend.app:app --reload
```

Backend docs:

```text
http://127.0.0.1:8000/docs
```

### Frontend

```bash
cd /Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment/frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

To change the frontend API URL locally, create `frontend/.env` from `frontend/.env.example`.

To change backend CORS origins locally, create `backend/.env` from `backend/.env.example` and export those values before starting the backend.

## Deployment Notes

- Do not deploy a local `venv/` folder.
- AWS should install Python dependencies from `backend/requirements.txt`.
- The backend entrypoint is `backend.app:app`.
- The root `Dockerfile` is ready to build the FastAPI backend container.

## AWS Strategy

### Frontend on Amplify

- Deploy the repo with [amplify.yml](/Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment/amplify.yml).
- In Amplify environment variables, set:

```text
VITE_API_BASE_URL=https://your-backend-domain-or-alb
```

### Backend on ECS Fargate

- Build the backend image using the root [Dockerfile](/Users/gaajarlasheshugoud/Desktop/Projects/nlp-sentiment/Dockerfile).
- Push the image to ECR.
- Run it in ECS Fargate.
- Set this environment variable on the ECS task:

```text
ALLOWED_ORIGINS=https://your-amplify-domain.amplifyapp.com
```

- If you later add a custom domain, include that too as a comma-separated value.

## Docker

Build:

```bash
docker build -t nlp-sentiment-backend .
```

Run:

```bash
docker run -p 8000:8000 nlp-sentiment-backend
```
