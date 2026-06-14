# AIops SRE Project

An intelligent Site Reliability Engineering (SRE) platform demonstrating automated monitoring, anomaly detection, root cause analysis (RCA), and self-healing remediation.

## 🏗 Architecture

The system uses a **Sidecar-Orchestrator pattern** to decouple the intelligence layer from the management plane.

```mermaid
graph TD
    DG[Data Generator] -->|Metrics/Logs| Store[(JSONL Storage)]
    Store -->|Read| MLE[ML Engine]
    MLE -->|Anomaly Alert| ORC[Orchestrator]
    ORC -->|RCA Request| MLE
    MLE -->|Root Cause| ORC
    ORC -->|Fix Request| DG
    ORC -->|State Updates| DB[Incident State]
    DB -->|Poll| DASH[Monitoring Dashboard]
```

## 📂 Directory Structure

```text
aiops-sre/
├── data-generator/             # Python: Simulated environment & fault injection
│   ├── generator.py            # Main simulation loop
│   ├── scenarios.py            # Fault definitions (CPU, RAM, Latency)
│   └── trigger_fault.py        # CLI tool to inject manual faults
├── ml-engine/                  # Python: AI/ML Engine (FastAPI)
│   ├── main.py                 # API Entry point
│   ├── detectors/
│   │   ├── isolation_forest.py # Anomaly detection logic
│   │   └── preprocessor.py     # Data normalization
│   └── rca/
│       ├── correlation.py      # Temporal & causal analysis
│       └── log_analyzer.py     # Log pattern extraction
├── orchestrator/              # Node.js: Control Plane (Express)
│   ├── src/
│   │   └── server.js           # API, Watchdog, and Remediation Manager
│   └── package.json
├── dashboard/                  # Frontend: Real-time UI
│   └── index.html              # SRE Dashboard
└── venv/                       # Python Virtual Environment
```

## 🚀 Getting Started

### 1. Prerequisites
- Node.js (v18+)
- Python 3.12+

### 2. Installation
```bash
# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn scikit-learn pandas numpy

# Install Node dependencies
cd orchestrator
npm install
cd ..
```

### 3. Running the Project
Run these in separate terminals:

**Data Generator:**
```bash
/Users/baba/projects/AIops/venv/bin/python data-generator/generator.py
```

**ML Engine:**
```bash
/Users/baba/projects/AIops/venv/bin/python ml-engine/main.py
```

**Orchestrator:**
```bash
cd orchestrator && node src/server.js
```

### 4. Testing the Flow
1. Open `http://localhost:3000`
2. Inject a fault:
   ```bash
   python3 data-generator/trigger_fault.py Database CPU_SPIKE
   ```
3. Observe the **Detected $\rightarrow$ Analyzing $\rightarrow$ Remediating $\rightarrow$ Resolved** flow on the dashboard.
