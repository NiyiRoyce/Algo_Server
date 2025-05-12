import socket
import ssl
import argparse
import logging
import gzip
from pathlib import Path
from io import BytesIO

# Constants
MAX_PAYLOAD_SIZE = 1024
BUFFER_SIZE = 1024

# Logging setup
logging.basicConfig(level=logging.DEBUG, format="DEBUG: %(message)s")


def send_string(sock: socket.socket, query: str) -> None:
    """
    Send a query string to the server and log the response.
    """
    payload = query.encode("utf-8") + b"\x00"
    sock.sendall(payload)
    response = sock.recv(BUFFER_SIZE).decode("utf-8").strip()
    logging.debug(f"Query: '{query}' | Response: {response}")


def send_basic(host: str, port: int, file_path: Path = None, query: str = None) -> None:
    """
    Basic connection mode to send query strings or file lines.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5)
            sock.connect((host, port))
            logging.debug(f"[BASIC MODE] Connected to {host}:{port}")

            if query:
                send_string(sock, query)
            elif file_path:
                with file_path.open("r", encoding="utf-8") as file:
                    for line in file:
                        line = line.strip()
                        if line:
                            send_string(sock, line)
    except Exception as e:
        logging.error(f"[BASIC MODE] Error: {e}")


def compress_file(file_path: Path) -> bytes:
    """
    Compress a file's contents using gzip.
    """
    with file_path.open("rb") as f:
        raw_data = f.read()

    buffer = BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb") as gz:
        gz.write(raw_data)
    return buffer.getvalue()


def create_connection(host: str, port: int, ssl_enabled: bool, certfile: Path, keyfile: Path) -> socket.socket:
    """
    Create a socket connection with optional SSL encryption.
    """
    sock = socket.create_connection((host, port), timeout=5)

    if ssl_enabled:
        if not certfile or not keyfile:
            raise ValueError("SSL is enabled but certfile/keyfile is missing")
        
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        context.load_cert_chain(certfile=certfile, keyfile=keyfile)
        sock = context.wrap_socket(sock, server_hostname=host)
        logging.debug(f"[SECURE MODE] SSL connection established to {host}:{port}")
    return sock


def send_secure(
    host: str,
    port: int,
    cert_path: Path,
    file_path: Path = None,
    query: str = None,
    compress: bool = False,
) -> None:
    """
    Secure connection mode (with SSL) to send query strings or file data.
    """
    try:
        # Create secure socket connection with SSL if enabled
        with create_connection(host, port, ssl_enabled=True, certfile=cert_path, keyfile=cert_path) as secure_sock:
            logging.debug(f"[SECURE MODE] SSL connection established to {host}:{port}")

            if query:
                send_string(secure_sock, query)

            elif file_path:
                if compress:
                    compressed = compress_file(file_path)
                    secure_sock.sendall(compressed)
                    response = secure_sock.recv(BUFFER_SIZE).decode("utf-8").strip()
                    logging.debug(f"[COMPRESSED] Response:\n{response}")
                else:
                    with file_path.open("r", encoding="utf-8") as file:
                        for line in file:
                            line = line.strip()
                            if line:
                                send_string(secure_sock, line)
    except Exception as e:
        logging.error(f"[SECURE MODE] Error: {e}")


def parse_args():
    """
    Parse command-line arguments.
    """
    parser = argparse.ArgumentParser(description="TCP client for querying the server.")
    parser.add_argument('--host', required=True, help="Server IP address")
    parser.add_argument('--port', type=int, required=True, help="Server port")
    parser.add_argument('--mode', choices=['basic', 'secure'], required=True, help="Connection mode")
    parser.add_argument('--file', type=str, help="Path to input file")
    parser.add_argument('--query', type=str, help="Single query string")
    parser.add_argument('--cert', type=str, help="Path to SSL certificate (required in secure mode)")
    parser.add_argument('--compress', action='store_true', help="Compress file before sending (secure mode only)")
    return parser.parse_args()


def send_query(sock: socket.socket, query: str = None, file_path: Path = None, compress: bool = False) -> None:
    """
    Sends the query or file contents to the server based on the parameters.
    """
    # Ensure query does not exceed max payload size
    if query and len(query.encode("utf-8")) > MAX_PAYLOAD_SIZE:
        logging.error(f"Query exceeds {MAX_PAYLOAD_SIZE} bytes.")
        return

    if query:
        send_string(sock, query)
    elif file_path:
        send_secure(sock.getpeername()[0], sock.getpeername()[1], None, file_path, query, compress)


def load_config() -> dict:
    """
    Load configuration from config.ini file.
    """
    config = {
        "host": "127.0.0.1",
        "port": 65432,
        "mode": "basic",
        "file": None,
        "query": None,
        "cert": None,
        "compress": False,
    }

    # Example mock config loading (this would normally read from a config file)
    return config


def main():
    """
    Main function to run the client.
    """
    args = parse_args()

    if not args.query and not args.file:
        logging.error("You must provide either --query or --file.")
        return

    if args.query and len(args.query.encode("utf-8")) > MAX_PAYLOAD_SIZE:
        logging.error(f"Query exceeds {MAX_PAYLOAD_SIZE} bytes.")
        return

    file_path = Path(args.file) if args.file else None
    query = args.query

    # Handle the connection mode (basic or secure)
    if args.mode == 'secure':
        if not args.cert:
            logging.error("SSL mode requires --cert to be specified.")
            return
        cert_path = Path(args.cert)
        send_secure(args.host, args.port, cert_path, file_path, query, compress=args.compress)
    else:
        send_basic(args.host, args.port, file_path, query)


if __name__ == "__main__":
    main()
