# AutoOps – Planner-Based AI SRE Agent for Kubernetes

AutoOps is a **planner-based AI agent** designed for Kubernetes operations and troubleshooting.
It uses an **LLM as a planner** to decide *what action to take*, while the **agent safely executes those actions**
using real Kubernetes and Prometheus data via **MCP (Model Context Protocol)**.

This project demonstrates **true agentic behavior** — not rule-based automation and not a chatbot.

---

## 🚀 Key Features

- 🧠 LLM-driven planning (no hardcoded intent rules)
- 🔐 Safe execution via MCP
- 📊 Live Prometheus CPU metrics
- 📦 Cluster-wide Kubernetes pod discovery
- 🧪 Grounded execution (no hallucinated pods or namespaces)
- 🧩 Planner → Executor → Explainer architecture
- 🏗️ Production-style agent design

---

## 🧠 Core Idea

**LLMs plan.  
Agents execute.  
Tools act.**

AutoOps follows this principle strictly.

---

## 🔁 High-Level Flow

```
User Input
   ↓
Agent
   ↓
LLM (Planner)
   ↓
Agent (Validation & Grounding)
   ↓
MCP Tools (Kubernetes / Prometheus)
   ↓
LLM (Explanation)
   ↓
User Output
```

---

## 📌 Example Interaction

**User**
```
how many pods are running in the namespace monitoring
```

**LLM Planner Output**
```json
{
  "tool": "list_pods",
  "arguments": {
    "namespace": "monitoring"
  }
}
```

---

## 🧩 Architecture Components

| Component | Responsibility |
|---------|----------------|
| Agent | Orchestrates planning and execution |
| LLM | Understands intent, plans actions, explains results |
| MCP Server | Secure tool gateway |
| Kubernetes Tools | Pod discovery, status |
| Prometheus Tools | CPU metrics |
| Ollama | Local LLM runtime |

---

## 📂 Project Structure

```
autoOps/
├── agent/
│   ├── agent.py
│   ├── llm.py
│   └── mcp_client.py
├── mcp_server/
│   ├── server.py
│   ├── tool_registry.py
│   └── tools/
│       ├── k8s.py
│       └── prometheus.py
├── README.md
└── requirements.txt
```

---

## 🛠️ Prerequisites

- Python 3.9+
- Kubernetes cluster (kind / minikube / real cluster)
- Prometheus (kube-prometheus-stack)
- Ollama (local LLM)

---

## ⚙️ Setup Instructions

### Install Ollama
```bash
brew install ollama
brew services start ollama
ollama pull mistral
```

### Install dependencies
```bash
pip install -r requirements.txt
```

### Start MCP server
```bash
uvicorn mcp_server.server:app --reload --port 3333
```

### Run agent
```bash
python agent/agent.py
```

---

## 🧪 Example Queries

```
how many pods are running in the namespace monitoring
```

```
give the cpu details of prometheus-monitoring-kube-prometheus-prometheus-0
```

---

## 🔐 Safety

- LLM never executes tools directly
- Agent validates and grounds all actions
- No hallucinated cluster state

---

## 📜 License

MIT
