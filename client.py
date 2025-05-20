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

    Parameters:
        config_file (str): Path to the config file.
    
    Returns:
        dict: A dictionary containing the configuration values.
    """
    config = ConfigParser()
    if not config.read(config_file):
        logging.error(f"Could not read config file: {config_file}")
        raise FileNotFoundError(f"Failed to read config file: {config_file}")

    try:
        return {
            "host": config.get("CLIENT", "host", fallback="127.0.0.1"),
            "port": config.getint("CLIENT", "port", fallback=65432),
            "ssl_enabled": config.getboolean("CLIENT", "ssl_enabled", fallback=False),
            "ca_cert": config.get("CLIENT", "ca_cert", fallback=None),  # for SSL validation
            "certfile": config.get("SERVER", "certfile", fallback=None),  # use SERVER section
            "keyfile": config.get("SERVER", "keyfile", fallback=None),  # use SERVER section
        }
    except Exception as e:
        logging.error(f"Error reading config: {e}")
        raise

def send_string(sock: socket.socket, query: str) -> None:
    """
    Sends the query string to the server and waits for the response.

    Parameters:
        sock (socket.socket): The socket connection.
        query (str): The query string to send.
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

    # Log the response
    resp_text = response.decode("utf-8").strip()
    if resp_text.startswith("ERROR"):
        logging.error(f"Server error: {resp_text}")
    else:
        logging.info(f"Server says: {resp_text}")

def create_connection(host: str, port: int, ssl_enabled: bool,
                      certfile: Optional[Path], keyfile: Optional[Path],
                      ca_cert: Optional[Path]) -> socket.socket:
    """
    Creates and returns a socket connection, optionally wrapped in SSL.

    Parameters:
        host (str): The host to connect to.
        port (int): The port to connect to.
        ssl_enabled (bool): Flag to enable SSL.
        certfile (Optional[Path]): Path to the certificate file (if SSL is enabled).
        keyfile (Optional[Path]): Path to the key file (if SSL is enabled).
        ca_cert (Optional[Path]): Path to the certificate authority file (if validating server SSL).
    
    Returns:
        socket.socket: The socket connection.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if ssl_enabled:
        logging.debug("Attempting SSL connection...")
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)

        # Optionally, load a certificate authority file to validate the server's SSL cert
        if ca_cert:
            context.load_verify_locations(cafile=str(ca_cert))
            context.verify_mode = ssl.CERT_REQUIRED  # Ensure server cert is valid

        # Bypass certificate verification (accept self-signed cert)
        context.check_hostname = False  # Do not check hostnames in the cert
        context.verify_mode = ssl.CERT_NONE  # Disable certificate verification (for development)

        if certfile and keyfile:
            context.load_cert_chain(certfile=str(certfile), keyfile=str(keyfile))
        elif certfile:
            context.load_cert_chain(certfile=str(certfile))

        sock = context.wrap_socket(sock, server_hostname=host)

    try:
        sock.connect((host, port))
        logging.info(f"Connected to {host}:{port} (SSL: {ssl_enabled})")
    except (socket.error, ssl.SSLError) as e:
        logging.error(f"Error connecting to server: {e}")
        raise

    return sock

def send_query(sock: socket.socket, query: str) -> None:
    """
    Send the query string to the server, and print the response.

    Parameters:
        sock (socket.socket): The socket connection.
        query (str): The query string to send.
    """
    if query:
        if len(query.encode("utf-8")) > MAX_PAYLOAD_SIZE:
            logging.error(f"Query exceeds {MAX_PAYLOAD_SIZE} bytes.")
            return
        send_string(sock, query)
    else:
        logging.error("Query cannot be empty.")

def parse_args() -> argparse.Namespace:
    """
    Parse command line arguments.

    Returns:
        argparse.Namespace: Parsed arguments.
    """
    parser = argparse.ArgumentParser(description="TCP client for querying the server.")
    parser.add_argument('--query', type=str, required=True, help="The query string to send to the server.")
    return parser.parse_args()

def main() -> None:
    """
    Main function to connect to the server and send the query.
    """
    try:
        # Load the config and command-line arguments
        config = load_config()
        args = parse_args()
        query = args.query

        certfile = Path(config["certfile"]) if config["certfile"] else None
        keyfile = Path(config["keyfile"]) if config["keyfile"] else None
        ca_cert = Path(config["ca_cert"]) if config["ca_cert"] else None

        if config["ssl_enabled"] and not certfile:
            logging.error("SSL is enabled but no certificate was provided.")
            return

        # Create a connection to the server
        sock = create_connection(
            host=config["host"],
            port=config["port"],
            ssl_enabled=config["ssl_enabled"],
            certfile=certfile,
            keyfile=keyfile,
            ca_cert=ca_cert
        )

        # Send the query to the server
        send_query(sock, query)

        # Close the socket
        sock.close()

    except Exception as e:
        logging.error(f"Error occurred: {e}")

if __name__ == "__main__":
    main()
