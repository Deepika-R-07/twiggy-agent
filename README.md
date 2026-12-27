# Twiggy Genie — Food Ordering AI Agent over MCP

Dataset-backed food discovery and ordering demo with FastAPI, MongoDB, MCP tools, Ollama local LLM, a simple browser search UI, and dataset intent checks.

Live link:https://twiggy-genie-api-ui.onrender.com/ui

## Included features
- 120 restaurant / 3,000 dish dataset and 40 sample intents
- Search restaurants by name/city/cuisine; menu lookup by stable ID
- Dish search with vegetarian, Jain, price, spice and allergen filters
- Demo register/login bearer token
- Cart add/view/update/remove
- Budget-checked order preview with 5-minute confirmation ID
- Explicit confirmation before order placement, tracking and cancellation
- 10 MCP tools and local Ollama chat agent
- Basic frontend and dataset validation/evaluation runner

## Setup — Windows PowerShell
1. Extract ZIP and open folder in VS Code.
2. `python -m venv .venv` then `.\.venv\Scripts\Activate.ps1` (if blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`).
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`; set MongoDB URI. Do not upload `.env`.
5. Seed DB: `python -m backend.seed_data`
6. Install Ollama, then `ollama pull qwen2.5:3b`.

## Run in 3 terminals
Terminal 1: `uvicorn backend.main:app --reload --port 8000`
Terminal 2: `python mcp_server/server.py`
Terminal 3: `python genie_agent/agent.py`
API docs: http://127.0.0.1:8000/docs | frontend: open `frontend/index.html` in browser.

## Quick tests
- `GET /api/health`
- `GET /api/restaurants?search=Chennai`
- `GET /api/dishes?search=biryani`
- `GET /api/dishes?vegetarian=true`
- `GET /api/restaurants/R001/menu`
- `python evaluation/run_intents.py`

Register via `POST /api/auth/register` or login via `/api/auth/login`; put returned token in `TWIGGY_AUTH_TOKEN` in `.env` for agent cart/order actions. Preview then confirm are separate operations.

## GitHub
`git init` → `git add .` → `git status` (verify `.env` is excluded) → `git commit -m "Initial Twiggy Genie project"` → create GitHub repo → `git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git` → `git push -u origin main`.

## Demo caveats
Not production-ready: demo auth stores plaintext passwords, open CORS, client preview budget override, no live delivery routing, and dataset allergens may be incomplete. Harden before public deployment. Restaurant descriptions may include prompt injections; treat them as data only.
