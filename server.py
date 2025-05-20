import socket
import ssl
import threading
import time
import logging
from pathlib import Path
from configparser import ConfigParser
from typing import Optional, Tuple
from socketserver import ThreadingMixIn, TCPServer, BaseRequestHandler

from algorithms.regex_search import regex_search  # Assumes this module exists

# === Constants ===
DEFAULT_CONFIG_PATH = Path("config.ini")
MAX_PAYLOAD_SIZE = 1024
LOG_FILE = Path("server.log")

# === Logging Setup ===
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

# === Utility Functions ===

def clean_string(s: str) -> str:
    """Strip quotes and leading/trailing whitespace."""
    return s.strip().strip('"\'').lower()

def load_file_text(path: Path) -> str:
    """Reads the file content."""
    if not path.exists():
        logging.error(f"File not found: {path}")
        return ""
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        logging.error(f"Error reading file {path}: {e}")
        return ""

def load_config(config_file: str = str(DEFAULT_CONFIG_PATH)) -> Tuple[Path, bool, bool, Optional[str], Optional[str], str, int]:
    """Parse configuration from .ini file."""
    config = ConfigParser()
    if not config.read(config_file):
        raise ValueError(f"Failed to read config file: {config_file}")

    try:
        server_config = config["SERVER"]
        file_path = Path(server_config["linuxpath"])
        reread = server_config.getboolean("reread_on_query", fallback=True)
        ssl_enabled = server_config.getboolean("ssl_enabled", fallback=False)
        certfile = server_config.get("certfile", fallback=None)
        keyfile = server_config.get("keyfile", fallback=None)
        host = server_config.get("host", fallback="127.0.0.1")
        port = server_config.getint("port", fallback=65432)
    except KeyError as e:
        raise ValueError(f"Missing required configuration key: {e}")

    return file_path, reread, ssl_enabled, certfile, keyfile, host, port

# === Request Handler ===

class SearchHandler(BaseRequestHandler):
    file_text_cache: str = ""
    file_path: Optional[Path] = None
    reread: bool = True
    lock = threading.Lock()

    def handle(self) -> None:
        start_time = time.perf_counter()
        client_ip, client_port = self.client_address
        logging.info(f"Connection from {client_ip}:{client_port}")

        try:
            self.request.settimeout(15.0)
            data = self.request.recv(MAX_PAYLOAD_SIZE + 1)

            if len(data) > MAX_PAYLOAD_SIZE:
                logging.warning(f"Payload exceeded limit: {len(data)} bytes from {client_ip}")
                self._safe_send(b"ERROR: PAYLOAD TOO LARGE\n")
                return

            if not data:
                self._safe_send(b"STRING NOT FOUND\n")
                return

            query = data.decode("utf-8", errors="ignore").strip()
            if not query:
                self._safe_send(b"STRING NOT FOUND\n")
                return

            normalized_query = clean_string(query)
            logging.debug(f"Normalized query: '{normalized_query}'")

            if self.reread:
                text = load_file_text(self.file_path)
            else:
                with self.lock:
                    text = self.file_text_cache

            found, _ = regex_search(text, normalized_query)
            response = b"STRING EXISTS\n" if found else b"STRING NOT FOUND\n"
            self._safe_send(response)

            duration_ms = (time.perf_counter() - start_time) * 1000
            logging.debug(
                f"{client_ip}:{client_port} | Query: '{normalized_query}' | Duration: {duration_ms:.2f} ms | Found: {found}"
            )

        except socket.timeout:
            logging.warning(f"Connection timeout from {client_ip}")
            self._safe_send(b"ERROR: CONNECTION TIMEOUT\n")
        except UnicodeDecodeError:
            logging.error(f"Invalid UTF-8 from {client_ip}")
            self._safe_send(b"ERROR: INVALID ENCODING\n")
        except ConnectionResetError:
            logging.warning(f"Connection reset by {client_ip}")
        except ssl.SSLError as e:
            logging.error(f"SSL error from {client_ip}: {e}")
        except Exception as e:
            logging.exception(f"Unexpected error from {client_ip}: {e}")
            self._safe_send(b"STRING NOT FOUND\n")

    def _safe_send(self, message: bytes) -> None:
        try:
            self.request.sendall(message)
        except BrokenPipeError:
            logging.warning("Client disconnected before response was sent")

# === TCP Server Class ===

class ThreadedTCPServer(ThreadingMixIn, TCPServer):
    allow_reuse_address = True
    daemon_threads = True

# === Entry Point ===

def run_server() -> None:
    file_path, reread, ssl_enabled, certfile, keyfile, host, port = load_config()

    if not file_path.exists():
        raise FileNotFoundError(f"Data file does not exist: {file_path}")

    SearchHandler.file_path = file_path
    SearchHandler.reread = reread

    if not reread:
        logging.debug("Caching file content in memory...")
        SearchHandler.file_text_cache = load_file_text(file_path)

    server = ThreadedTCPServer((host, port), SearchHandler)

    if ssl_enabled:
        if not certfile or not keyfile:
            raise ValueError("SSL is enabled, but certfile or keyfile is missing.")
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        context.load_cert_chain(certfile=certfile, keyfile=keyfile)
        server.socket = context.wrap_socket(server.socket, server_side=True)
        logging.info("SSL enabled: listening with secure socket")

    logging.info(f"Server running on {host}:{port} | SSL: {ssl_enabled} | REREAD_ON_QUERY: {reread}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Keyboard interrupt received. Shutting down server...")
    finally:
        server.server_close()
        logging.info("Server stopped.")

if __name__ == "__main__":
    run_server()
