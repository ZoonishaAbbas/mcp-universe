# 🌌 MCP Universe

**Discover • Verify • Analyze • Audit MCP Servers**

MCP Universe is a Python-based platform for discovering, cataloging, verifying, and analyzing Model Context Protocol (MCP) servers. It combines data from the official MCP Registry and GitHub to provide a centralized catalog with protocol verification, transport classification, security auditing, and an interactive dashboard.

## ✨ Features

- **Server Discovery:** Collects MCP server records from the official MCP Registry and GitHub.
- **Unified Catalog:** Combines collected records into a centralized JSON-based dataset.
- **Endpoint Discovery:** Identifies available remote server endpoints.
- **Protocol Verification:** Checks remote MCP endpoints through initialization and tool-list requests.
- **Transport Classification:** Identifies STDIO and remote HTTP-based server information.
- **Security Audit:** Detects potential security concerns using heuristic analysis.
- **Interactive Dashboard:** Provides server search, filtering, statistics, and detailed results.
- **Server Comparison:** Allows users to compare server information.
- **REST API:** Exposes server data and statistics through FastAPI endpoints.

## 🔄 Workflow

```text
MCP Registry + GitHub
          |
          v
    Data Collection
          |
          v
    Data Aggregation
          |
          v
   Unified Server Catalog
          |
          v
    Endpoint Discovery
          |
          v
  MCP Protocol Verification
          |
          v
  Transport Classification
          |
          v
      Security Audit
          |
          v
    Data Processing
          |
          v
      FastAPI Backend
          |
          v
  Interactive Dashboard
```

## 📊 Dataset & Scan Results

Current recorded dataset:

| Metric | Count |
|---|---:|
| Official MCP Registry | 5,065 |
| GitHub Repositories | 1,000 |
| Combined Catalog | 6,065 |
| Discovered Endpoints | 4,776 |
| Protocol Verification Records | 4,621 |
| STDIO Records | 477 |

### Protocol Verification

| Status | Count |
|---|---:|
| VERIFIED | 1,784 |
| PROTOCOL_ERROR | 2,720 |
| TIMEOUT | 117 |

### Security Audit

| Metric | Count |
|---|---:|
| Records Audited | 6,065 |
| Servers with Findings | 52 |
| Total Findings | 62 |
| Scan Errors | 0 |

*Statistics represent the current recorded dataset and may change after future scans.*

## 🛠️ Technology Stack

- Python 3.12
- FastAPI
- HTML, CSS, JavaScript
- MCP Protocol
- GitHub
- Official MCP Registry
- JSON

## 📁 Project Structure

```text
mcp-universe/
│
├── app.py
├── mcp_universe.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── registry_servers.json
│   ├── registry_metadata.json
│   ├── all_servers.json
│   └── security_audit.json
│
└── web/
    └── index.html
```

## ⚙️ Installation

**1. Clone the repository**

```bash
git clone https://github.com/ZoonishaAbbas/mcp-universe.git
```

**2. Open the project directory**

```bash
cd mcp-universe
```

**3. Create a virtual environment**

```bash
python -m venv venv
```

**4. Activate it (Windows PowerShell)**

```powershell
.\venv\Scripts\Activate.ps1
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

## ▶️ Run the Application

Start the FastAPI server:

```bash
uvicorn app:app --reload
```

Open the dashboard:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## 🔌 API Endpoints

| Endpoint | Description |
|---|---|
| `/api/stats` | Dashboard statistics |
| `/api/servers` | Server search and filtering |
| `/api/compare` | Server comparison |

Example requests:

```http
GET /api/stats
GET /api/servers?q=github
GET /api/servers?protocol_status=STDIO
GET /api/servers?protocol_status=VERIFIED
GET /api/compare
```

## 🔐 Security & Limitations

- Remote verification performs MCP initialization and tool-list requests only.
- MCP tools are not executed during verification.
- Security findings are heuristic indicators, not confirmed vulnerabilities.
- Protocol verification does not guarantee server security or complete functionality.
- STDIO classification and remote protocol verification are separate properties.
- Results depend on endpoint availability and collected metadata.

## 🚀 Future Improvements

- Automated data synchronization.
- Advanced security analysis.
- Historical server monitoring.
- Improved endpoint health checks.
- Exportable security reports.
- Expanded MCP ecosystem analytics.

## 👩‍💻 Author

**Zoonisha Abbas**

GitHub: [ZoonishaAbbas](https://github.com/ZoonishaAbbas)

**Repository:** [MCP Universe](https://github.com/ZoonishaAbbas/mcp-universe)

---

*Explore the MCP Ecosystem. One Universe, Thousands of Servers.* 🌌
