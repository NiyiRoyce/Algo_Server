import socket
import ssl
import subprocess
import time
import pytest
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# === Configuration Paths ===
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.ini"
LOG_FILE = PROJECT_ROOT / "server.log"
CERT_FILE = PROJECT_ROOT / "certs/server.crt"
KEY_FILE = PROJECT_ROOT / "certs/server.key"

HOST = "127.0.0.1"
PORT = 65432

# === Server Launch ===
@pytest.fixture(scope="module")
def start_ssl_server():
    server_proc = subprocess.Popen(
        ["python", "server.py"],
        cwd=PROJECT_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    time.sleep(2)  # Give server time to start
    yield
    server_proc.terminate()
    server_proc.wait(timeout=5)

# === SSL Client Helper ===
@pytest.fixture
def ssl_client():
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE  # Use CERT_REQUIRED if validating certs

    def send(query: str) -> str:
        with socket.create_connection((HOST, PORT), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname="localhost") as ssock:
                ssock.sendall(query.encode("utf-8"))
                return ssock.recv(1024).decode("utf-8").strip()

    return send

# === Tests ===

def test_query_found(start_ssl_server, ssl_client):
    resp = ssl_client("test")
    assert resp in {"STRING EXISTS", "STRING NOT FOUND"}

def test_query_not_found(start_ssl_server, ssl_client):
    resp = ssl_client("thisshouldnotmatchanythinginfile")
    assert resp == "STRING NOT FOUND"

def test_empty_query(start_ssl_server, ssl_client):
    resp = ssl_client("\n")
    assert resp == "STRING NOT FOUND"

def test_too_large_payload(start_ssl_server, ssl_client):
    resp = ssl_client("a" * 2048)
    assert "ERROR: PAYLOAD TOO LARGE" in resp

def test_regex_special_chars(start_ssl_server, ssl_client):
    resp = ssl_client(r".*")
    assert resp in {"STRING EXISTS", "STRING NOT FOUND"}

def test_response_time(start_ssl_server, ssl_client):
    start = time.time()
    resp = ssl_client("test")
    duration = time.time() - start
    assert duration < 2.0, f"Server took too long: {duration:.2f}s"
    assert resp in {"STRING EXISTS", "STRING NOT FOUND"}

def test_concurrent_clients(start_ssl_server, ssl_client):
    queries = ["test", "randomtext", ".", "nothinghere"] * 5

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(ssl_client, queries))

    for result in results:
        assert result in {
            "STRING EXISTS",
            "STRING NOT FOUND",
            "ERROR: PAYLOAD TOO LARGE",
            "ERROR: CONNECTION TIMEOUT",
        }

def test_log_contains_query_entry(start_ssl_server):
    time.sleep(1)  # Allow server to flush logs
    assert LOG_FILE.exists(), "server.log file does not exist"

    log_content = LOG_FILE.read_text()
    assert "Query:" in log_content or "Connection from" in log_content
