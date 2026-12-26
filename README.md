
# 🌌 MCP Universe

**Discover • Verify • Compare • Analyze MCP Servers**

MCP Universe is a Python-based platform for discovering, cataloging, verifying, comparing, and analyzing Model Context Protocol (MCP) servers.

It collects server records from the Official MCP Registry and GitHub, combines them into a centralized catalog, and provides protocol verification, transport classification, heuristic security analysis, repository comparison, and an interactive dashboard.

## ✨ Features

- **Server Discovery:** Collects MCP server records from the Official MCP Registry and GitHub.
- **Unified Catalog:** Aggregates collected records into a centralized JSON-based dataset.
- **Endpoint Discovery:** Identifies available remote MCP endpoints.
- **Protocol Verification:** Tests remote endpoints through MCP initialization and tool-listing requests.
- **Transport Classification:** Identifies STDIO and remote HTTP-based server information.
- **Security Analysis:** Uses heuristic checks to identify potential security indicators.
- **Interactive Dashboard:** Provides search, filtering, statistics, and detailed server information.
- **Repository Comparison:** Allows users to compare MCP server repositories side by side.
- **REST API:** Exposes server information and statistics through FastAPI.
- **Workflow Automation:** Uses GitHub Actions to automate data collection, processing, analysis, testing, and catalog updates.

## 🔄 Project Workflow

```text
Official MCP Registry + GitHub
             |
             v
      Data Collection
             |
             v
     Data Validation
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

## ⚙️ Automated Workflow

MCP Universe uses **GitHub Actions** to automate its data pipeline.

The workflow performs:

1. Collects server records from the Official MCP Registry.
2. Collects MCP-related repositories from GitHub.
3. Validates and processes collected data.
4. Extracts registry metadata and merges server records.
5. Categorizes and classifies the ecosystem.
6. Runs heuristic security analysis.
7. Analyzes protocol verification results.
8. Generates updated project documentation.
9. Runs automated unit tests.
10. Commits and pushes updated catalog data when changes are detected.

The workflow supports manual execution and scheduled weekly updates.

## 📊 Dataset & Scan Results

Current recorded dataset:

| Metric | Count |
|---|---:|
| Combined Catalog Records | 11,085 |
| Discovered Endpoints | 4,776 |
| Protocol Verification Records | 4,621 |
| STDIO Records | 477 |

### Protocol Verification

| Status | Count |
|---|---:|
| VERIFIED | 1,784 |
| PROTOCOL_ERROR | 2,720 |
| TIMEOUT | 117 |
| AUTH_REQUIRED | 0 |
| CONNECTION_FAILED | 0 |

### Security Audit

| Metric | Count |
|---|---:|
| Records Audited | 11,085 |
| Servers with Findings | 63 |
| Total Heuristic Findings | 73 |
| Scan Errors | 0 |

*Statistics represent the currently recorded dataset and may change after future updates.*

## 🛠️ Technology Stack

- Python 3.12
- FastAPI
- HTML, CSS, JavaScript
- MCP Protocol
- GitHub Actions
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
├── .github/
│   └── workflows/
│       └── update-catalog.yml
│
├── scripts/
│   ├── collect_registry.py
│   ├── collect_github.py
│   ├── validate.py
│   ├── merge_servers.py
│   ├── categorize.py
│   ├── security_audit.py
│   └── analyze_protocol_results.py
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

- Remote protocol verification performs MCP initialization and tool-listing requests only.
- MCP tools are not executed during verification.
- Security findings are heuristic indicators, not confirmed vulnerabilities.
- Protocol verification does not guarantee server security or complete functionality.
- STDIO classification and remote protocol verification are separate properties.
- Results depend on endpoint availability and collected metadata.
- Catalog records should not be interpreted as unique or currently operational servers.

## 📚 Credits, Data Sources & Attribution

MCP Universe collects publicly available server metadata and information from:

- **Official MCP Registry:** https://registry.modelcontextprotocol.io/
- **GitHub:** https://github.com/

Individual MCP servers, repositories, names, descriptions, and associated materials belong to their respective authors and owners.

Original repository links and available license information are retained wherever possible. Third-party code, packages, and metadata remain subject to their respective licenses and terms.

MCP Universe is an independent project and is not officially affiliated with or endorsed by the MCP Registry or individual server developers.

## 🚀 Future Improvements

- Advanced security analysis.
- Historical server monitoring.
- Improved endpoint health checks.
- Exportable security reports.
- Expanded MCP ecosystem analytics.
- Enhanced repository comparison.

## 👩‍💻 Author

**Zoonisha Abbas**

GitHub: https://github.com/ZoonishaAbbas

**Repository:** https://github.com/ZoonishaAbbas/mcp-universe

---

*Explore the MCP Ecosystem. One Universe, Thousands of Servers.* 🌌
