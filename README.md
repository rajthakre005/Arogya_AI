# 🏥 AROGYA AI — AI-Powered Healthcare Monitoring Assistant

> **"Your health, intelligently monitored."**

Arogya AI is a multi-agent, RAG-powered healthcare monitoring assistant built with **LangGraph**, **FastAPI**, and **React** (Vite + Tailwind CSS). It provides personalized health assessments, medication tracking, fitness monitoring, and medical information retrieval — all powered by agentic AI workflows.

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Project Structure](#project-structure)
3. [Technology Stack](#technology-stack)
4. [Installation](#installation)
5. [Configuration](#configuration)
6. [Setting Up the Knowledge Base](#setting-up-the-knowledge-base)
7. [Running the Application](#running-the-application)
8. [API Endpoints](#api-endpoints)
9. [Example Usage](#example-usage)
10. [LangGraph Workflow](#langgraph-workflow)
11. [Agent Descriptions](#agent-descriptions)
12. [Tool Descriptions](#tool-descriptions)
13. [RAG Pipeline](#rag-pipeline)
14. [Healthcare PDF Compliance](#healthcare-pdf-compliance)
15. [Architecture Mapping](#architecture-mapping)
16. [Viva Questions & Answers](#viva-questions--answers)
17. [Safety & Privacy](#safety--privacy)
18. [Future Improvements](#future-improvements)

---

## Architecture Overview

```
                    USER
                     │
                     ▼
              AROGYA AI API
                  FastAPI
                     │
                     ▼
          HEALTH ASSESSMENT AGENT
                     │
              ┌──────┴──────┐
              ▼              ▼
          RAG TOOL       HEALTH DATA
              │              TOOL
              ▼              ▼
        CHROMA / RAG    HEALTH METRICS
              │
              └──────┬──────┘
                     ▼
             HEALTH REPORT
                     │
                     ▼
         HEALTH MONITORING AGENT
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
     Medication   Fitness    Health
       Tool        Tool     Insights
          │          │          │
          └──────────┼──────────┘
                     ▼
              FINAL RESPONSE
                     │
                     ▼
               AROGYA AI
```

---

## Project Structure

```
ArogyaAI/
│
├── backend/                         # FastAPI Backend
│   ├── main.py                      # FastAPI routes & CORS / SSE endpoints
│   ├── workflow.py                  # LangGraph StateGraph orchestration
│   ├── config.py                    # Centralized settings & configuration
│   ├── agents/                      # LangGraph agent definitions
│   │   ├── __init__.py
│   │   ├── health_assessment_agent.py
│   │   └── health_monitoring_agent.py
│   └── services/                    # Tools and RAG Services
│       ├── __init__.py
│       ├── healthcare_tools.py      # Healthcare tool definitions
│       └── rag_service.py           # RAG search database ingestion
│
├── database/                        # Database management layer
│   ├── __init__.py
│   ├── connection.py                # Database connection & schema setup
│   └── crud.py                      # Database operations (medications, metrics, goals)
│
├── frontend/                        # React + Vite Frontend
│   ├── src/
│   │   ├── components/              # UI components
│   │   │   ├── Dashboard.jsx        # Analytics Dashboard
│   │   │   ├── HealthGoals.jsx      # Goals tracker
│   │   │   ├── HealthMetrics.jsx    # Health metrics logging
│   │   │   ├── HealthQuery.jsx      # AI Health Assistant (chat/report interface)
│   │   │   └── MedicationTracker.jsx# Medication reminder schedule
│   │   │   └── layout/              # Common layouts
│   │   ├── App.jsx                  # React application entry point
│   │   ├── main.jsx                 # Entry point for rendering
│   │   └── index.css                # CSS styles & Tailwind configuration
│   ├── package.json                 # Frontend dependencies
│   └── vite.config.js               # Vite configurations
│
├── data/                            # Persistent databases
│   ├── healthcare_knowledge/        # Source healthcare PDFs for RAG
│   ├── healthcare_vector_db/        # Chroma Vector DB (auto-generated)
│   └── arogya.db                    # SQLite database (auto-generated)
│
├── create_knowledge_base.py         # Setup sample healthcare documents
├── seed_data.py                     # Seed database with sample records
├── requirements.txt                 # Backend Python dependencies
├── .env.example                     # Environment template file
└── README.md                        # Project documentation
```

---

## Technology Stack

| Component | Technology |
|---|---|
| LLM | Groq (llama-3.3-70b-versatile) via LangChain |
| Embeddings | Google Generative AI (gemini-embedding-001) |
| Vector Store | Chroma |
| Workflow | LangGraph (StateGraph) |
| Backend | FastAPI + Uvicorn |
| Frontend | React (Vite + Tailwind CSS 4 + Framer Motion) |
| Database | SQLite (health tracking) + Chroma (RAG) |
| PDF Processing | PyPDF |

---

## Installation

### 1. Clone / Navigate to the project

```bash
cd "d:\Agentic AI\Arogya AI"
```

### 2. Create a virtual environment

```bash
python -m venv arogya_env
arogya_env\Scripts\activate       # Windows
# source arogya_env/bin/activate  # Linux/Mac
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
copy .env.example .env
# Edit .env and add your real API keys
```

---

## Configuration

Create a `.env` file in the root directory with:

```env
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

---

## Setting Up the Knowledge Base

### Step 1: Add Healthcare PDFs

Place healthcare PDF documents inside:

```
data/healthcare_knowledge/
```

Recommended sources:
- [MedlinePlus](https://medlineplus.gov/)
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/)
- [WHO](https://www.who.int/)

### Step 2: Generate sample knowledge (optional)

```bash
python create_knowledge_base.py
```

### Step 3: Create the Chroma database

```bash
python -c "from backend.services.rag_service import RAGService; r = RAGService(); r.process_and_create_embeddings()"
```

This will process all PDFs in `data/healthcare_knowledge/` and store embeddings in Chroma.

### Step 4: Seed sample health data (optional)

```bash
python seed_data.py
```

---

## Running the Application

### 1. Start the FastAPI Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

- API will be available at: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

### 2. Start the React Frontend

Open a new terminal, navigate to the frontend directory, install dependencies, and run the dev server:

```bash
cd frontend
npm install
npm run dev
```

- UI will be available at: `http://localhost:5173`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status check |
| GET | `/health` | Health check |
| POST | `/execute-workflow` | Run full Arogya AI workflow |
| POST | `/execute-workflow-stream` | Run workflow with Server-Sent Events (SSE) for streaming updates |
| POST | `/add-medication` | Add medication to tracker |
| GET | `/medications` | List active medications |
| DELETE | `/medications/{med_id}` | Delete medication record |
| POST | `/record-metrics` | Record daily health metrics |
| GET | `/metrics-summary` | Get recent metrics summary |
| DELETE | `/metrics/{metric_id}` | Delete health metric record |
| POST | `/add-health-goal` | Add a health goal |
| GET | `/health-goals` | List active health goals |
| DELETE | `/health-goals/{goal_id}` | Delete health goal record |
| DELETE | `/delete-health-data` | Delete all user health data |

---

## Example Usage

### Example API Request

```bash
curl -X POST http://localhost:8000/execute-workflow \
  -H "Content-Type: application/json" \
  -d '{"query": "I have been feeling tired and have a headache. What health information should I know and what should I monitor?"}'
```

### Example Response (Abbreviated)

```json
{
  "response": "AROGYA AI HEALTH REPORT\n\n1. User Health Concern:\nFatigue and headache symptoms...\n\n2. Available Health Information:\nBased on the healthcare knowledge base...\n\n3. Health Metrics Summary:\nYour recent metrics show...\n\n4. Warning Signs:\n- Sudden severe headache...\n\n⚕️ Disclaimer: This information is for educational and health-monitoring purposes only..."
}
```

### Sample Questions

- "What information is available about headaches?"
- "Help me track my medication schedule."
- "Analyze my weekly fitness data."
- "What should I monitor if I have poor sleep?"
- "Give me a summary of my health metrics."

---

## LangGraph Workflow

```
START
  ↓
health_assessment          ← HealthAssessmentAgent.agent_node()
  ↓ (conditional routing)
health_assessment_tools    ← HealthAssessmentAgent.tool_node()
  ↓ (loops back)
health_assessment
  ↓ (when no more tool calls)
health_monitoring          ← HealthMonitoringAgent.agent_node()
  ↓ (conditional routing)
health_monitoring_tools    ← HealthMonitoringAgent.tool_node()
  ↓ (loops back)
health_monitoring
  ↓ (when no more tool calls)
END
```

**Routing functions:**
- `route_assessment()` — routes to tools or monitoring based on `tool_calls`
- `route_health_monitoring()` — routes to tools or END based on `tool_calls`

---

## Agent Descriptions

### Health Assessment Agent (`backend/agents/health_assessment_agent.py`)
- **Role:** Receives user health query, uses RAG + health data tools to gather information, generates AROGYA AI HEALTH REPORT
- **Tools:** `health_information_tool`, `medication_information_tool`, `health_metrics_tool`, `health_risk_tool`
- **Architecture:** `__init__()`, `agent_node()`, `tool_node()` structure

### Health Monitoring Agent (`backend/agents/health_monitoring_agent.py`)
- **Role:** Takes the health report and provides actionable monitoring guidance with medication tracking, fitness insights
- **Tools:** `medication_tracker_tool`, `fitness_summary_tool`, `health_information_tool`, `medication_information_tool`
- **Architecture:** `__init__()`, `agent_node()`, `tool_node()` structure

---

## Tool Descriptions

| # | Tool | Purpose |
|---|---|---|
| 1 | `health_information_tool` | RAG retrieval of medical/health information |
| 2 | `medication_information_tool` | RAG retrieval of medication-specific info |
| 3 | `health_metrics_tool` | Record/summarize health metrics (SQLite) |
| 4 | `health_risk_tool` | Basic rule-based health risk assessment |
| 5 | `medication_tracker_tool` | CRUD for medication schedules (SQLite) |
| 6 | `fitness_summary_tool` | Fitness/activity data summary (SQLite) |

---

## RAG Pipeline

1. **Document Loading:** `PyPDFLoader` loads PDFs from `data/healthcare_knowledge/`
2. **Text Splitting:** `RecursiveCharacterTextSplitter` (chunk_size=512, overlap=128)
3. **Embedding:** `GoogleGenerativeAIEmbeddings` (gemini-embedding-001)
4. **Storage:** `Chroma` vector store in `data/healthcare_vector_db/`
5. **Retrieval:** `.as_retriever(search_kwargs={"k": 5})` returns top-5 relevant chunks

---

## Healthcare PDF Compliance

| PDF Requirement | Implementation |
|---|---|
| Health data integration | ✅ SQLite + health_metrics_tool |
| Medication management | ✅ medication_tracker_tool + medication_information_tool |
| Fitness monitoring | ✅ fitness_summary_tool + health metrics |
| Medical information retrieval | ✅ RAG via health_information_tool |
| Healthcare compliance | ✅ Safety rules in system prompts |
| Personalized healthcare guidance | ✅ Health Assessment Report |
| Health analytics | ✅ health_metrics_tool summaries + health_risk_tool |
| Patient safety | ✅ Disclaimer + safety rules + warning signs |
| Data privacy | ✅ .env for keys + delete endpoint + synthetic data |
| LangGraph workflow | ✅ StateGraph with conditional routing |
| FastAPI backend | ✅ Full REST API |
| Multiple healthcare tools | ✅ 6 tools implemented |
| Automated health reports | ✅ AROGYA AI HEALTH REPORT |

---

## Architecture Mapping

| Friend's Project | → | Arogya AI |
|---|---|---|
| `CareerAssessmentAgent` | → | `HealthAssessmentAgent` |
| `JobSearchAgent` | → | `HealthMonitoringAgent` |
| `get_resume_data()` | → | `health_information_tool()` |
| `job_search_tool()` | → | Healthcare tools (6 tools) |
| `career_report` | → | `health_report` |
| Job Search workflow | → | Healthcare monitoring workflow |
| Adzuna API | → | Healthcare RAG + SQLite |
| Resume PDF | → | Healthcare knowledge PDFs |
| `resume_vector_db` | → | `healthcare_vector_db` |
| `resume_collection` | → | `healthcare_collection` |
| `route_assessment()` | → | `route_assessment()` |
| `route_job_search()` | → | `route_health_monitoring()` |
| `ExecuteWorkflow` | → | `ExecuteWorkflow` |
| `AgentState` | → | `AgentState` |

---

## Viva Questions & Answers

### Q1: What is Arogya AI?
**A:** Arogya AI is an AI-powered Healthcare Monitoring Assistant that uses multiple AI agents, RAG (Retrieval Augmented Generation), tool calling, and LangGraph workflows to provide health assessments, medication tracking, fitness monitoring, and medical information retrieval.

### Q2: What architecture does Arogya AI use?
**A:** It uses a multi-agent architecture with LangGraph StateGraph for workflow orchestration. Two agents — HealthAssessmentAgent and HealthMonitoringAgent — work in sequence, each with their own tool-calling capabilities. The workflow uses conditional routing to loop between agent nodes and tool nodes until the task is complete.

### Q3: What is RAG and how is it used here?
**A:** RAG (Retrieval Augmented Generation) is a technique where the LLM retrieves relevant information from a knowledge base before generating a response. In Arogya AI, healthcare PDFs are processed into embeddings using Google Generative AI, stored in a Chroma vector database, and retrieved at query time to provide accurate, source-backed health information.

### Q4: What LLM does Arogya AI use?
**A:** It uses Groq's hosted `llama-3.3-70b-versatile` model via LangChain's `ChatGroq` integration for fast inference.

### Q5: How does tool calling work?
**A:** Tools are Python functions decorated with `@tool` from LangChain. The LLM is given access to these tools via `bind_tools()`. When the LLM decides to call a tool, it generates a structured `tool_calls` response. The `tool_node()` function intercepts these calls, executes the corresponding tool function, and returns the results as `ToolMessage` objects.

### Q6: What is LangGraph and why use it?
**A:** LangGraph is a library for building stateful, multi-agent workflows as graphs. It uses `StateGraph` with nodes (agents, tools) and edges (transitions). We use conditional edges to route between agent processing and tool execution, enabling iterative tool use. This is more powerful than a simple sequential pipeline.

### Q7: How does Arogya AI handle patient safety?
**A:** The system has strict safety rules embedded in the agent system prompts: no disease diagnosis, no medication prescription, no fabricated information, mandatory disclaimers, emergency warning sign highlighting, and recommendations for professional medical consultation.

### Q8: What databases does Arogya AI use?
**A:** Two databases: (1) **Chroma** — vector store for RAG healthcare knowledge retrieval; (2) **SQLite** — relational database for user-specific health tracking data (medications, metrics, goals). They serve different purposes and are kept separate.

### Q9: How does medication tracking work?
**A:** Users can add medications with name, dosage, schedule, and reminder time via the API or React Frontend. The `medication_tracker_tool` provides CRUD operations. The system tracks adherence status but does NOT prescribe or recommend medication changes.

### Q10: What is the health risk assessment?
**A:** The `health_risk_tool` performs a basic **rule-based** assessment using supplied health data (heart rate, blood pressure, BMI, sleep, activity). It flags values outside normal ranges with recommendations. It is explicitly labeled as NOT a medical diagnosis.

### Q11: How does the workflow route between agents?
**A:** The `route_assessment()` function checks if the last message has `tool_calls`. If yes, it routes to the tool node. If no, the assessment is complete and it routes to the monitoring agent. The same pattern applies to `route_health_monitoring()` which routes to tools or END.

### Q12: What embedding model is used?
**A:** Google's `gemini-embedding-001` model via `GoogleGenerativeAIEmbeddings` from `langchain-google-genai`.

### Q13: How does Arogya AI handle privacy?
**A:** API keys are stored in `.env` files (never hardcoded), synthetic data is used for development, a data deletion endpoint (`DELETE /delete-health-data`) is provided, and the system avoids storing unnecessary personal information.

### Q14: Can Arogya AI diagnose diseases?
**A:** No. Arogya AI explicitly does NOT diagnose diseases, prescribe medication, or claim medical certainty. It provides health information for monitoring and educational purposes and always recommends professional medical consultation for serious concerns.

### Q15: What is the difference between the two agents?
**A:** The **HealthAssessmentAgent** gathers information (RAG retrieval, health metrics, risk assessment) and generates a health report. The **HealthMonitoringAgent** takes that report and provides actionable guidance including medication tracking, fitness insights, and wellness recommendations.

---

## Safety & Privacy

### Safety Rules
- ❌ Does not diagnose diseases
- ❌ Does not prescribe medication
- ❌ Does not recommend dosage changes
- ❌ Does not fabricate medical information
- ✅ Uses RAG-retrieved knowledge where possible
- ✅ Includes medical disclaimers
- ✅ Highlights emergency warning signs
- ✅ Recommends professional consultation

### Privacy
- Environment variables for API keys
- Synthetic sample data for development
- Data deletion endpoint
- No unnecessary personal data storage
- Clear distinction between demo and real data

---

## Future Improvements

1. **Voice Input:** Add speech-to-text for health queries
2. **Image Analysis:** Medical image analysis capability
3. **Wearable Integration:** Connect to fitness trackers / wearables
4. **Advanced Analytics:** Time-series health trend analysis
5. **Multi-Language Support:** Support for Hindi, Marathi, and other Indian languages
6. **Notification System:** Push notifications for medication reminders
7. **Doctor Dashboard:** Separate interface for healthcare providers
8. **HIPAA Compliance:** Full compliance implementation for production use
9. **Advanced RAG:** Multi-modal RAG with medical images and structured data
10. **Health Journey Tracking:** Long-term health progress visualization

---

## ⚕️ Disclaimer

> This information is for educational and health-monitoring purposes only and is not a substitute for professional medical advice. Always consult a qualified healthcare professional for medical concerns.

---

**Built with ❤️ by Arogya AI Team**
