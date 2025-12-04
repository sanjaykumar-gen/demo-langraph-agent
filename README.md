# Demo LangGraph Multi-Agent Chatbot

A FastAPI-based multi-agent chatbot system using LangGraph and Azure OpenAI. The system employs four specialized agents that work in parallel to provide comprehensive responses, which are then synthesized into a final answer.

## Architecture

### Multi-Agent System
- **Agent 1 (Business Analyst)**: Focuses on requirements, use-cases, and high-level impact
- **Agent 2 (System Architect)**: Focuses on architecture, components, and data flow
- **Agent 3 (Backend Engineer)**: Focuses on APIs, database design, and core logic
- **Agent 4 (DevOps/Reliability)**: Focuses on deployment, scalability, and monitoring
- **Synthesizer**: Combines all agent responses into a coherent final answer

### Features
- **Parallel Processing**: All agents process requests simultaneously using LangGraph
- **Dual API Modes**:
  - Non-streaming endpoint (`/api/chat`)
  - Server-Sent Events (SSE) streaming endpoint (`/api/chat/stream`)
- **Comprehensive Logging**: Detailed logs for agent lifecycle (START → PROCESSING → COMPLETE)
- **Error Handling**: Graceful error handling with detailed error messages

## Tech Stack

- **Framework**: FastAPI
- **LLM Integration**: LangChain + Azure OpenAI
- **Graph Orchestration**: LangGraph
- **Server**: Uvicorn
- **Python**: 3.12+

## Setup

### Prerequisites
- Python 3.12 or higher
- Azure OpenAI API access

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd demo-langraph
```

2. Create a virtual environment:
```bash
cd backend
python3 -m venv testing
source testing/bin/activate  # On Windows: testing\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
Create a `.env` file in the root directory with:
```env
AZURE_OPENAI_ENDPOINT=<your-endpoint>
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_DEPLOYMENT=<your-deployment-name>
AZURE_OPENAI_API_VERSION=<api-version>
```

## Running the Application

Start the server:
```bash
cd backend
python -m uvicorn app.main:app --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Non-Streaming Chat
**POST** `/api/chat`

Request:
```json
{
  "message": "Explain microservices architecture"
}
```

Response:
```json
{
  "agent1": "...",
  "agent2": "...",
  "agent3": "...",
  "agent4": "...",
  "synthesis": "..."
}
```

### 2. Streaming Chat (SSE)
**POST** `/api/chat/stream`

Request:
```json
{
  "message": "Explain microservices architecture"
}
```

Response (Server-Sent Events):
```
data: {"event": "agent", "agent": "agent1", "content": "..."}
data: {"event": "agent", "agent": "agent2", "content": "..."}
data: {"event": "synthesis", "agent": "synthesizer", "content": "..."}
data: {"event": "done"}
```

### Testing with cURL

Non-streaming:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is Docker?"}'
```

Streaming:
```bash
curl -N -X POST http://localhost:8000/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "What is Kubernetes?"}'
```

## Project Structure

```
demo-langraph/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application & endpoints
│   │   └── llm/
│   │       ├── graph.py         # LangGraph workflow definition
│   │       ├── nodes.py         # Agent node implementations
│   │       └── state.py         # State management
│   └── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

## Logging

The application provides detailed logging for monitoring agent execution:

```
[STREAMING] Request received: What is Kubernetes?...
[STREAMING] Starting graph execution
[STREAMING] START - Agent: agent1
[STREAMING] PROCESSING - Agent: agent1 is working...
[STREAMING] COMPLETE - Agent: agent1 | Event: AGENT | Content length: 245 chars
[STREAMING] All agents completed, sending done event
```

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT License
