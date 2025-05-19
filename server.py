import socket
import ssl
import threading
import time
import logging
from pathlib import Path
from typing import Optional, Tuple
from configparser import ConfigParser
from socketserver import ThreadingMixIn, TCPServer, BaseRequestHandler

# Import your search algorithm
from algorithms.binary_search import binary_search

# === Configuration ===
CONFIG_PATH = Path("config.ini")
MAX_PAYLOAD_SIZE = 1024
LOG_FILE = Path("server.log")

# === Logging ===
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def clean_string(s: str) -> str:
    """
    Removes surrounding quotes and trims leading/trailing spaces from the string.
    """
    return s.strip().strip('"\'')  # trim quotes and spaces

def load_config(config_file: str = "config.ini") -> Tuple[Path, bool, bool, Optional[str], Optional[str], str, int]:
    config = ConfigParser()
    if not config.read(config_file):
        raise ValueError(f"Failed to read config file: {config_file}")
    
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

def load_file_text(path: Path) -> str:
    """
    Loads the entire file content as a string.
    """
    if not path.exists():
        logging.error(f"File not found: {path}")
        return ""
    
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        logging.error(f"Error reading file {path}: {e}")
        return ""

class SearchHandler(BaseRequestHandler):
    file_text_cache: str = ""
    file_path: Optional[Path] = None
    reread: bool = True
    lock = threading.Lock()

    def handle(self):
        start_time = time.perf_counter()
        client_ip, client_port = self.client_address
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        logging.info(f"Connection from {client_ip}:{client_port}")

        try:
            self.request.settimeout(15.0)
            data = self.request.recv(MAX_PAYLOAD_SIZE + 1)

            if len(data) > MAX_PAYLOAD_SIZE:
                logging.warning(f"Payload from {client_ip} exceeded limit: {len(data)} bytes")
                self.request.sendall(b"ERROR: PAYLOAD TOO LARGE\n")
                return

            if not data:
                logging.warning(f"No data received from {client_ip}")
                self.request.sendall(b"STRING NOT FOUND\n")
                return

            query = data.decode("utf-8", errors="ignore").strip()
            if not query:
                logging.warning(f"Empty query from {client_ip}")
                self.request.sendall(b"STRING NOT FOUND\n")
                return

            query = clean_string(query).lower()
            logging.debug(f"Normalized query: '{query}'")

            if self.reread:
                text = load_file_text(self.file_path)
                logging.debug(f"Re-read file for query from {client_ip}")
            else:
                with self.lock:
                    text = self.file_text_cache

            found, _ = binary_search(
                text=text,
                search_string=query,
                case_sensitive=False,  # Optionally make this configurable
                whole_word=False       # Optionally make this configurable
            )

            response = b"STRING EXISTS\n" if found else b"STRING NOT FOUND\n"
            self.request.sendall(response)

            duration_ms = (time.perf_counter() - start_time) * 1000
            logging.debug(
                f"{timestamp} | Query: '{query}' | IP: {client_ip} | Duration: {duration_ms:.3f} ms | Found: {found}"
            )

        except socket.timeout:
            logging.warning(f"Connection timeout from {client_ip}")
            try:
                self.request.sendall(b"ERROR: CONNECTION TIMEOUT\n")
            except BrokenPipeError:
                logging.error(f"Client {client_ip} closed connection before timeout message")
        except ConnectionResetError:
            logging.warning(f"Connection reset by peer: {client_ip}")
        except ssl.SSLError as e:
            logging.error(f"SSL error from {client_ip}: {e}")
        except UnicodeDecodeError:
            logging.error(f"Invalid UTF-8 received from {client_ip}")
            try:
                self.request.sendall(b"ERROR: INVALID ENCODING\n")
            except BrokenPipeError:
                pass
        except Exception as e:
            logging.exception(f"Unexpected error from {client_ip}: {e}")
            try:
                self.request.sendall(b"STRING NOT FOUND\n")
            except BrokenPipeError:
                pass

class ThreadedTCPServer(ThreadingMixIn, TCPServer):
    daemon_threads = True
    allow_reuse_address = True

def run_server():
    file_path, reread, ssl_enabled, certfile, keyfile, host, port = load_config()

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    SearchHandler.file_path = file_path
    SearchHandler.reread = reread

    if not reread:
        logging.debug("Preloading file into memory...")
        SearchHandler.file_text_cache = load_file_text(file_path)
        logging.debug("File preloaded into memory")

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
        logging.info("Server interrupted. Shutting down...")
    finally:
        server.server_close()
        logging.info("Server shut down.")

if __name__ == "__main__":
    run_server()
