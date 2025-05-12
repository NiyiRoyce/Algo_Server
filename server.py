import socket
import ssl
import threading
import time
import logging
import importlib.util
import os
from pathlib import Path
from typing import Optional, Set, Tuple
from configparser import ConfigParser
from socketserver import ThreadingMixIn, TCPServer, BaseRequestHandler

# === Configuration ===
CONFIG_PATH = Path("config.ini")
ALGORITHMS_DIR = Path("algorithms")
MAX_PAYLOAD_SIZE = 1024
LOG_FILE = Path("server.log")  # Log file in the root directory

# === Logging ===
# Set up logging to both file and console
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),  # Write logs to file
        logging.StreamHandler()  # Print logs to console
    ]
)


def load_config(config_file: str = "config.ini") -> Tuple[Path, bool, bool, Optional[str], Optional[str], str, int]:
    """
    Load server configuration from config.ini.

    Returns:
        Tuple of (file path, reread on query flag, SSL enabled flag, cert path, key path, host, port)
    """
    config = ConfigParser()
    config.read(config_file)

    try:
        file_path = config.get("SERVER", "linuxpath")
        reread = config.getboolean("SERVER", "reread_on_query")
        ssl_enabled = config.getboolean("SERVER", "ssl_enabled")
        certfile = config.get("SERVER", "certfile", fallback=None)
        keyfile = config.get("SERVER", "keyfile", fallback=None)
        host = config.get("SERVER", "host", fallback="0.0.0.0")
        port = config.getint("SERVER", "port", fallback=65432)
    except Exception as e:
        raise ValueError(f"Invalid config.ini format: {e}")

    return Path(file_path), reread, ssl_enabled, certfile, keyfile, host, port


def load_file_lines(path: Path) -> Set[str]:
    """
    Load all lines in a file into a set (stripped of whitespace).

    Args:
        path: Path to the file.

    Returns:
        Set of lines from the file.
    """
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        return {line.strip() for line in f if line.strip()}


def load_algorithms() -> None:
    """
    Dynamically load all Python modules from the algorithms directory.
    """
    for module_name in os.listdir(ALGORITHMS_DIR):
        if module_name.endswith(".py") and module_name != "__init__.py":
            module_path = ALGORITHMS_DIR / module_name
            spec = importlib.util.spec_from_file_location(module_name[:-3], module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            logging.debug(f"Loaded algorithm: {module_name[:-3]}")  # Log algorithm loading


class SearchHandler(BaseRequestHandler):
    """
    Request handler that searches for full-line string matches in a file.
    """
    file_lines_cache: Set[str] = set()
    file_path: Optional[Path] = None
    reread: bool = True
    lock = threading.Lock()

    def handle(self):
        start_time = time.perf_counter()
        client_ip = self.client_address[0]

        try:
            data = self.request.recv(MAX_PAYLOAD_SIZE).rstrip(b"\x00")
            query = data.decode("utf-8", errors="ignore").strip()

            if not query:
                self.request.sendall(b"STRING NOT FOUND\n")
                return

            if self.reread:
                lines = load_file_lines(self.file_path)
            else:
                with self.lock:
                    lines = self.file_lines_cache

            found = query in lines
            response = b"STRING EXISTS\n" if found else b"STRING NOT FOUND\n"
            self.request.sendall(response)

            # Execute all algorithms
            for algorithm in globals().values():
                if callable(getattr(algorithm, "run", None)):
                    algorithm.run(query)

            duration_ms = (time.perf_counter() - start_time) * 1000
            logging.debug(
                f"{time.strftime('%Y-%m-%d %H:%M:%S')} | Query: '{query}' | "
                f"IP: {client_ip} | Duration: {duration_ms:.3f} ms | Found: {found}"
            )

        except Exception as e:
            logging.error(f"Exception from {client_ip}: {e}")  # Log error
            try:
                self.request.sendall(b"STRING NOT FOUND\n")
            except Exception:
                pass


class ThreadedTCPServer(ThreadingMixIn, TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def run_server():
    """
    Start and run the TCP server (with optional SSL).
    """
    file_path, reread, ssl_enabled, certfile, keyfile, host, port = load_config()

    SearchHandler.file_path = file_path
    SearchHandler.reread = reread

    if not reread:
        logging.debug("Preloading file into memory...")  # Log when preloading file
        SearchHandler.file_lines_cache = load_file_lines(file_path)

    # Load all algorithms
    load_algorithms()

    server = ThreadedTCPServer((host, port), SearchHandler)

    if ssl_enabled:
        if not certfile or not keyfile:
            raise ValueError("SSL is enabled but certfile/keyfile is missing in config.ini")

        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        context.load_cert_chain(certfile=certfile, keyfile=keyfile)
        server.socket = context.wrap_socket(server.socket, server_side=True)
        logging.debug("SSL enabled: Listening securely")

    logging.info(f"Server running on {host}:{port} | SSL: {ssl_enabled} | REREAD_ON_QUERY: {reread}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Server interrupted. Shutting down...")  # Log when server is interrupted
    finally:
        server.server_close()
        logging.info("Server shut down.")  # Log server shutdown


if __name__ == "__main__":
    run_server()
