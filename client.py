import socket
import ssl
import logging
import gzip
import argparse
from pathlib import Path
from io import BytesIO
from configparser import ConfigParser
from typing import Optional

# Constants
MAX_PAYLOAD_SIZE = 1024
BUFFER_SIZE = 1024

# Logging Setup
logging.basicConfig(level=logging.DEBUG, format="DEBUG: %(message)s")

def load_config(config_file: str = "config.ini") -> dict:
    config = ConfigParser()
    config.read(config_file)

    try:
        return {
            "host": config.get("CLIENT", "host", fallback="127.0.0.1"),
            "port": config.getint("CLIENT", "port", fallback=65432),
            "ssl_enabled": config.getboolean("CLIENT", "ssl_enabled", fallback=False),
            "certfile": config.get("SERVER", "certfile", fallback=None),
            "keyfile": config.get("SERVER", "keyfile", fallback=None)
        }
    except Exception as e:
        logging.error(f"Error reading config: {e}")
        raise

def send_string(sock: socket.socket, query: str) -> None:
    payload = query.encode("utf-8") + b"\x00"
    sock.sendall(payload)
    response = sock.recv(BUFFER_SIZE).decode("utf-8").strip()
    logging.debug(f"Query: '{query}' | Response: {response}")

def compress_file(file_path: Path) -> bytes:
    with file_path.open("rb") as f:
        raw_data = f.read()

    buffer = BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb") as gz:
        gz.write(raw_data)
    return buffer.getvalue()

def create_connection(host: str, port: int, ssl_enabled: bool,
                      certfile: Optional[Path], keyfile: Optional[Path]) -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if ssl_enabled:
        logging.debug("Attempting SSL connection...")
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        if certfile and keyfile:
            context.load_cert_chain(certfile=str(certfile), keyfile=str(keyfile))
        elif certfile:
            context.load_cert_chain(certfile=str(certfile))
        sock = context.wrap_socket(sock, server_hostname=host)

    sock.connect((host, port))
    logging.info(f"Connected to {host}:{port} (SSL: {ssl_enabled})")
    return sock

def send_query(sock: socket.socket, query: str, file_path: Optional[Path] = None, compress: bool = False) -> None:
    if query:
        if len(query.encode("utf-8")) > MAX_PAYLOAD_SIZE:
            logging.error(f"Query exceeds {MAX_PAYLOAD_SIZE} bytes.")
            return
        send_string(sock, query)

    elif file_path:
        if compress:
            compressed = compress_file(file_path)
            sock.sendall(compressed)
            response = sock.recv(BUFFER_SIZE).decode("utf-8").strip()
            logging.debug(f"[COMPRESSED] Response: {response}")
        else:
            with file_path.open("r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if line:
                        send_string(sock, line)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TCP client for querying the server.")
    parser.add_argument('--file', type=str, help="Path to input file")
    parser.add_argument('--query', type=str, help="Single query string")
    parser.add_argument('--cert', type=str, help="Path to SSL certificate (overrides config)")
    parser.add_argument('--compress', action='store_true', help="Compress file before sending")
    return parser.parse_args()

def main() -> None:
    config = load_config()
    args = parse_args()

    file_path = Path(args.file) if args.file else None
    query = args.query

    if not query and not file_path:
        logging.error("You must provide either --query or --file.")
        return

    if file_path and not file_path.exists():
        logging.error(f"File not found: {file_path}")
        return

    certfile = Path(args.cert) if args.cert else (Path(config["certfile"]) if config["certfile"] else None)
    keyfile = Path(config["keyfile"]) if config["keyfile"] else None

    if config["ssl_enabled"] and not certfile:
        logging.error("SSL is enabled but no certificate was provided.")
        return

    sock = create_connection(
        host=config["host"],
        port=config["port"],
        ssl_enabled=config["ssl_enabled"],
        certfile=certfile,
        keyfile=keyfile
    )

    send_query(sock, query, file_path, compress=args.compress)
    sock.close()

if __name__ == "__main__":
    main()
