Twiggy Genie — System Architecture
1. Overview
Twiggy Genie is an AI-assisted food discovery and ordering project.
 It combines a web interface, a FastAPI backend, MongoDB data storage, an MCP server that exposes backend capabilities as tools, and a Python AI agent that can use those tools to answer food-ordering requests.
3. High-Level Architecture
                         User
                          |
                          v
                Web Frontend (HTML/JS)
                          |
                  HTTP requests (API)
                          v
                FastAPI Backend (8000)
                  |               |
                  v               v
             MongoDB         API endpoints
            Database        (restaurants,
                             dishes, etc.)
                                  ^
                                  |
                          API tool requests
                                  |
                                  v
                         MCP Server (8001)
                                  ^
                                  |
                           MCP Client Session
                                  |
                                  v
                         Twiggy Genie Agent
                                  |
                                  v
                      Ollama / Qwen 2.5 3B
                      (local language model)
4. Main Components
Frontend
- Provides the browser-based user interface.
- Sends HTTP requests to the backend API.
- In the Render deployment, the frontend is served by FastAPI under /ui.
FastAPI Backend
- Hosts REST API endpoints for the application.
- Handles requests for restaurant and dish data and other backend operations.
- Connects to MongoDB for persistent data storage.
- Serves API documentation through Swagger UI at /docs.
MongoDB
- Stores application data such as restaurants, dishes, and related records.
- The backend uses the configured MongoDB connection string and database name.
MCP Server
- Exposes selected backend functions as MCP tools for AI-agent use.
- The agent connects to the MCP server over HTTP.
- The MCP server calls backend API endpoints to retrieve or work with application data.
Twiggy Genie AI Agent
- Accepts user requests in natural language.
- Connects to the MCP server and invokes available tools when needed.
- Uses the language model to interpret requests and formulate responses.
Ollama / Qwen 2.5 3B
- Runs the local language model used by the agent.
- Supports natural-language understanding and response generation.
- This local model is not automatically hosted as part of the Render web deployment.
4. Request Flow
1. The user enters a food-related request in the frontend or interacts with the AI agent.
2. The agent interprets the request and identifies a suitable MCP tool.
3. The agent calls the MCP server over HTTP.
4. The MCP server forwards the required request to the FastAPI backend.
5. The backend reads or updates relevant data in MongoDB.
6. The backend returns a response to the MCP server.
7. The MCP server returns the tool result to the agent.
8. The agent generates a natural-language response for the user.
For direct web-interface requests, the frontend calls the FastAPI API and displays the returned result.
5. Technology Stack
Layer	Technology
Frontend	HTML, CSS, JavaScript
Backend API	Python, FastAPI
Database	MongoDB
AI Agent	Python
Tool Integration	Model Context Protocol (MCP)
Local LLM Runtime	Ollama
Language Model	Qwen 2.5 3B
API Documentation	FastAPI Swagger UI
Web Deployment	Render
6. Deployment Notes
- The FastAPI backend and bundled frontend are deployed on Render.
- Live API base URL: https://twiggy-genie-api-ui.onrender.com
- API documentation: https://twiggy-genie-api-ui.onrender.com/docs
- Web interface: https://twiggy-genie-api-ui.onrender.com/ui
- MongoDB requires a valid configured connection string.
- The MCP server and local Ollama model are separate services; they are not automatically deployed by the Render web service configuration.
- Render free-tier services may sleep when idle and take time to start again.
7. Architecture Summary
Twiggy Genie uses a layered architecture: the frontend provides user interaction, FastAPI manages application logic and data access, MongoDB stores application data, and the MCP server makes backend capabilities available to the Python AI agent. The agent uses a language model to understand natural-language requests and select tools to help users discover food options.
