# 🛡️ DarkAtlas Asset Management System
### Buguard Intern Task: AI Applications Track

An AI-powered module for the **DarkAtlas Attack Surface Monitoring (ASM)** platform. This system automates the ingestion, deduplication, and risk analysis of organizational assets using a **LangChain-driven agent** and **Llama 3.3**.

---

## 📂 Project Structure

```text
buguard_assesment/
├── 🐳 Dockerfile               # Container build instructions
├── 📦 docker-compose.yml       # Orchestrates App + PostgreSQL
├── 📄 requirements.txt         # Python dependencies
└── 🚀 src/
    ├── 🛠️ main.py               # FastAPI Entry point
    ├── 🧠 controllers/         # Core Business Logic
    │   ├── AgentController.py   # LangChain Agent Orchestration
    │   ├── RiskController.py    # Rule + AI Risk Scoring
    │   └── Preprocessing.py     # Data Ingestion & Deduplication
    ├── 🛣️ routes/              # API Endpoints (FastAPI Routers)
    │   ├── agent.py            # AI Agent Endpoint (/agent)
    │   └── bugaurd_import.py   # Bulk Data Import
    ├── 🔧 tools/               # Agent-Callable Tools
    │   └── AgentTool.py        # Query, Risk, Enrich, Report tools
    ├── 💾 models/              # Data Definitions
    │   ├── db/                 # SQLAlchemy Models
    │   └── schemas/            # Pydantic Validation Schemas
    └── 🧪 assets/              # Sample Dataset (assets.json)
```

---

## 🏗️ System Architecture

The platform integrates a high-level AI agent with a robust backend pipeline, allowing for both automated processing and natural-language interaction.

![alt text](test_images/chart-1.png)

### 🤖 Core AI Agent
The `AgentController` powers the **DarkAtlas Agent**, which uses **LangChain** to think step-by-step.
*   **Endpoint**: `POST /agent`
*   **Intelligence**: Llama 3.3 (via Groq)
*   **Capabilities**: Translates natural language into database queries, risk assessments, and full security reports.

---

## ⚙️ Logic Pipelines

### 📥 Data Ingestion & Deduplication
The `PreprocessingController` ensures that the asset inventory remains clean and up-to-date.

![alt text](test_images/chart-3.png)

| Step | Action | Logic |
| :--- | :--- | :--- |
| **1. Validate** | Pydantic + IP Check | Ensures schema compliance and valid IP formatting. |
| **2. Dedupe** | Type + Value Match | Identifies existing records to prevent redundancy. |
| **3. Merge** | Smart Sync | Union-merges tags, shallow-merges metadata, and updates `last_seen`. |
| **4. Restore** | Lifecycle Update | Automatically flips `stale` assets back to `active` upon re-discovery. |

### ⚖️ Hybrid Risk Scoring
We use a dual-layer approach to calculate the **Total Risk Score (0-100)**.

---
#### 1. Rule-Based (Deterministic)
*   **Expired Certificate**: `+40`
*   **Expiring Soon (<30d)**: `+20`
*   **Exposed SSH (Port 22)**: `+20`

#### 2. AI-Driven (Unstructured)
*   **Metadata Analysis**: Scores hidden risks in JSON fields (0-20).
*   **Tag Context**: Scores risk based on labels like `prod` or `internet-facing` (0-10).
*   **Banner Inspection**: Detects vulnerable software versions in service banners (0-10).

---

## 🌟 LangChain Capabilities

| Capability | Description |
| :--- | :--- |
| **NL Query** | Ask "Show me all expired certs on prod" to get filtered results. |
| **Risk Scoring** | Automated assessment and concise reasoning for any asset group. |
| **Enrichment** | Auto-classifies environment (Dev/Prod) and technology stacks. |
| **Report Gen** | Generates executive security summaries in natural language. |

---
## API Documentation

![alt text](test_images/image-api-docs.png)

---

## 🧪 Test Case Gallery



### Import Data

![alt text](test_images/image-1.png)

---

### Call agent to enrich and then generate report

![alt text](test_images/image-2.png)
![alt text](test_images/image-3.png)

---

### Find the expired data and calculate risk
![alt text](test_images/image-4.png)


---


## 🛠️ Setup & Deployment

### Prerequisites
*   Docker & Docker Compose
*   Groq API Key (for LLM features)

### Quick Start
1.  **Configure Environment**:
    Create `src/.env` with your keys:
    ```env
    GROQ_API_KEY=gsk_...
    DATABASE_URL=postgresql://postgres:postgres@db:5432/buguard
    BASE_URL=http://localhost:8000
    ```
2.  **Launch**:
    ```bash
    docker-compose up --build
    ```
3.  **Explore**:
    Visit `http://localhost:8000/docs` for the interactive API documentation.

---
