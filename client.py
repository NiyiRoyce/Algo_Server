import socket
import ssl
import logging
import argparse
from pathlib import Path
from configparser import ConfigParser
from typing import Optional

# Constants
MAX_PAYLOAD_SIZE = 1024
BUFFER_SIZE = 1024

# Logging Setup
logging.basicConfig(level=logging.DEBUG, format="DEBUG: %(message)s")

def load_config(config_file: str = "config.ini") -> dict:
    """
    Loads configuration from the config file.
    """
    config = ConfigParser()
    config.read(config_file)

    try:
        return {
            "host": config.get("CLIENT", "host", fallback="127.0.0.1"),
            "port": config.getint("CLIENT", "port", fallback=65432),
            "ssl_enabled": config.getboolean("CLIENT", "ssl_enabled", fallback=False),
            "certfile": config.get("SERVER", "certfile", fallback=None),  # use SERVER section
            "keyfile": config.get("SERVER", "keyfile", fallback=None),  # use SERVER section
        }
    except Exception as e:
        logging.error(f"Error reading config: {e}")
        raise

def send_string(sock: socket.socket, query: str) -> None:
    """
    Send the query string to the server.
    """
    payload = query.encode("utf-8")
    sock.sendall(payload)

    # Handle possible incomplete response
    response = b""
    while True:
        chunk = sock.recv(BUFFER_SIZE)
        response += chunk
        if len(chunk) < BUFFER_SIZE:
            break  # End of response
    logging.debug(f"Query: '{query}' | Response: {response.decode('utf-8').strip()}")

def create_connection(host: str, port: int, ssl_enabled: bool,
                      certfile: Optional[Path], keyfile: Optional[Path]) -> socket.socket:
    """
    Creates and returns a socket connection, optionally wrapped in SSL.
    If SSL is enabled, this function bypasses certificate verification for self-signed certificates.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if ssl_enabled:
        logging.debug("Attempting SSL connection...")
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        
        # Bypass certificate verification (accept self-signed cert)
        context.check_hostname = False  # Do not check hostnames in the cert
        context.verify_mode = ssl.CERT_NONE  # Disable certificate verification

        if certfile and keyfile:
            context.load_cert_chain(certfile=str(certfile), keyfile=str(keyfile))
        elif certfile:
            context.load_cert_chain(certfile=str(certfile))
        sock = context.wrap_socket(sock, server_hostname=host)

    sock.connect((host, port))
    logging.info(f"Connected to {host}:{port} (SSL: {ssl_enabled})")
    return sock


def send_query(sock: socket.socket, query: str) -> None:
    """
    Send the query string to the server, and print the response.
    """
    if query:
        if len(query.encode("utf-8")) > MAX_PAYLOAD_SIZE:
            logging.error(f"Query exceeds {MAX_PAYLOAD_SIZE} bytes.")
            return
        send_string(sock, query)

def parse_args() -> argparse.Namespace:
    """
    Parse command line arguments.
    """
    parser = argparse.ArgumentParser(description="TCP client for querying the server.")
    parser.add_argument('--query', type=str, help="Single query string")
    return parser.parse_args()

def main() -> None:
    """
    Main function to connect to the server and send the query.
    """
    config = load_config()
    args = parse_args()

    query = args.query

    if not query:
        logging.error("You must provide a query using --query.")
        return

    certfile = Path(config["certfile"]) if config["certfile"] else None
    keyfile = Path(config["keyfile"]) if config["keyfile"] else None

    if config["ssl_enabled"] and not certfile:
        logging.error("SSL is enabled but no certificate was provided.")
        return

    # Create a connection to the server
    sock = create_connection(
        host=config["host"],
        port=config["port"],
        ssl_enabled=config["ssl_enabled"],
        certfile=certfile,
        keyfile=keyfile
    )

    # Send the query to the server
    send_query(sock, query)

    # Close the socket
    sock.close()

if __name__ == "__main__":
    main()
