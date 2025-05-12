# 🔐 Algoscience Secure String Search Server

A high-performance, SSL-enabled multithreaded TCP server that accepts string queries and checks for exact line matches in large text files. Optimized for performance, compliance, and configurability — with full unit testing, benchmarking, and systemd service integration.

---

## 📦 Features

- ✅ Fully multithreaded TCP server with secure SSL support
- ✅ Handles unlimited concurrent client connections
- ✅ Exact line matching (no partial or fuzzy matches)
- ✅ Configurable file path via `config.ini`
- ✅ Toggle `REREAD_ON_QUERY` mode for dynamic file content
- ✅ SSL authentication (configurable on/off)
- ✅ Benchmarking support for multiple algorithms
- ✅ Handles large files (10K to 1M+ rows) with sub-millisecond speed (when cached)
- ✅ `systemd` service ready for Linux deployment
- ✅ Fully PEP8-compliant, type-annotated, and unit-tested with `pytest`
- ✅ Includes performance report in PDF format

---

## 🚀 Quick Start

### 1. Clone and Set Up

```bash
# Clone the project
git clone <repo_url> algoscience_server
cd algoscience_server

# (Optional) Create virtualenv
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

