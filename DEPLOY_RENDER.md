# Deploy Twiggy Genie API + browser search UI on Render

This deployment file hosts the FastAPI backend and the basic restaurant/dish search page.
It does NOT host the separate MCP server or local Ollama LLM agent; those require additional hosting/configuration.

## Deploy
1. Push this project folder to a GitHub repository (do not upload `.env` or `.venv`).
2. Sign in to Render and choose **New + > Blueprint**.
3. Connect the GitHub repository containing `render.yaml`.
4. Render will create the web service. In its Environment settings, add `MONGO_URI` with your MongoDB Atlas connection string. Keep it secret.
5. Deploy. Once live, visit:
   - `/` for API status
   - `/docs` for API Swagger
   - `/ui` for Twiggy Genie restaurant/dish search page
6. If the database is empty, seed it locally using your MongoDB Atlas URI: `python -m backend.seed_data`.

## Notes
- Render free services may sleep when idle and take time to wake.
- The app currently has demo authentication/security limitations. Do not use real customer passwords or payment details.
- Ollama and MCP agent are separate from this hosted API/UI deployment.
