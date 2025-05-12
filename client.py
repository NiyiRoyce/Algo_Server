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


# === Logging Setup ===
logging.basicConfig(level=logging.DEBUG, format="DEBUG: %(message)s")


def load_config(config_file: str = "config.ini") -> dict:
    """
    Load configuration from the config file.

    Args:
        config_file (str): Path to the configuration file.

    Returns:
        dict: Loaded configuration parameters.
    """
    config = ConfigParser()
    config.read(config_file)

    try:
        return {
            "host": config.get("SERVER", "host", fallback="127.0.0.1"),
            "port": config.getint("SERVER", "port", fallback=65432),
            "ssl_enabled": config.getboolean("SERVER", "ssl_enabled", fallback=False),
            "certfile": config.get("SERVER", "certfile", fallback=None),
            "keyfile": config.get("SERVER", "keyfile", fallback=None)
        }
    except Exception as e:
        logging.error(f"Error reading config: {e}")
        raise


def send_string(sock: socket.socket, query: str) -> None:
    """
    Send a query string to the server and receive the response.

    Args:
        sock (socket.socket): The socket to communicate through.
        query (str): The query string to send.
    """
    payload = query.encode("utf-8") + b"\x00"
    sock.sendall(payload)
    response = sock.recv(BUFFER_SIZE).decode("utf-8").strip()
    logging.debug(f"Query: '{query}' | Response: {response}")


def compress_file(file_path: Path) -> bytes:
    """
    Compress a file using gzip.

    Args:
        file_path (Path): The path to the file to compress.

    Returns:
        bytes: The compressed file data.
    """
    with file_path.open("rb") as f:
        raw_data = f.read()

    buffer = BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb") as gz:
        gz.write(raw_data)
    return buffer.getvalue()


def create_connection(host: str, port: int, ssl_enabled: bool, certfile: Optional[Path], keyfile: Optional[Path]) -> socket.socket:
    """
    Establish a connection to the server with optional SSL.

    Args:
        host (str): The server's hostname or IP.
        port (int): The port to connect to.
        ssl_enabled (bool): Whether to use SSL.
        certfile (Optional[Path]): Path to SSL certificate.
        keyfile (Optional[Path]): Path to SSL key file.

    Returns:
        socket.socket: The established socket connection.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if ssl_enabled:
        logging.debug("Attempting SSL connection...")
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        if certfile and keyfile:
            context.load_cert_chain(certfile=str(certfile), keyfile=str(keyfile))
        sock = context.wrap_socket(sock, server_hostname=host)

    sock.connect((host, port))
    logging.info(f"Connected to {host}:{port} (SSL: {ssl_enabled})")
    return sock


def send_query(sock: socket.socket, query: str, file_path: Optional[Path] = None, compress: bool = False) -> None:
    """
    Send a query or file contents to the server.

    Args:
        sock (socket.socket): The socket to communicate through.
        query (str): The query string to send.
        file_path (Optional[Path]): Path to a file to send instead of a query.
        compress (bool): Whether to compress the file before sending.
    """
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
    """
    Parse command-line arguments.

    Returns:
        argparse.Namespace: The parsed arguments.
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


def main() -> None:
    """
    Main entry point for the client.
    Connects to the server, sends queries or files, and handles responses.
    """
    # Load configuration
    config = load_config()

    # Parse command-line arguments
    args = parse_args()

    file_path = Path(args.file) if args.file else None
    query = args.query

    if not query and not file_path:
        logging.error("You must provide either --query or --file.")
        return

    if args.mode == 'secure' and not args.cert:
        logging.error("SSL mode requires --cert to be specified.")
        return

    # Check file existence
    if file_path and not file_path.exists():
        logging.error(f"File not found: {file_path}")
        return

    # Establish connection
    certfile = Path(args.cert) if args.cert else None
    sock = create_connection(args.host, args.port, config['ssl_enabled'], certfile, certfile)

    # Send query or file to server
    send_query(sock, query, file_path, compress=args.compress)

    # Close the socket connection
    sock.close()


if __name__ == "__main__":
    main()
