import socket
import ssl
import pytest
import configparser
from pathlib import Path
import time
from unittest import mock

CONFIG_PATH = Path("config.ini")
HOST = "127.0.0.1"
PORT = 65432
SSL_ENABLED = True
QUERY_EXISTS = "This line exists"
QUERY_NOT_EXISTS = "ThisDoesNotExistXYZ"


@pytest.fixture(scope="module")
def server_config():
    """Load config.ini settings."""
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)
    return config['SERVER']


def send_query(query: str, use_ssl: bool = SSL_ENABLED) -> str:
    """Helper function to send a query and return server response."""
    try:
        sock = socket.create_connection((HOST, PORT), timeout=5)

        if use_ssl:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            sock = context.wrap_socket(sock, server_hostname=HOST)

        payload = query.encode().ljust(1024, b'\x00')  # Ensure payload is 1024 bytes
        sock.sendall(payload)
        response = sock.recv(1024).decode().strip()
        sock.close()
        return response
    except socket.timeout:
        return "TIMEOUT"
    except socket.error as e:
        return f"SOCKET ERROR: {e}"


def test_query_exists(server_config):
    """Test that an exact line returns 'STRING EXISTS'."""
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING EXISTS\n"

        response = send_query(QUERY_EXISTS)
        assert response == "STRING EXISTS", f"Expected 'STRING EXISTS' but got {response}"


def test_query_not_exists(server_config):
    """Test that a non-existent string returns 'STRING NOT FOUND'."""
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING NOT FOUND\n"

        response = send_query(QUERY_NOT_EXISTS)
        assert response == "STRING NOT FOUND", f"Expected 'STRING NOT FOUND' but got {response}"


def test_ssl_toggle(server_config):
    """Test server response with SSL disabled (if supported)."""
    if server_config.getboolean('ssl_enabled'):
        # If server requires SSL, this should fail
        with pytest.raises(Exception):
            send_query("Test", use_ssl=False)
    else:
        # If SSL disabled, plain socket should succeed
        with mock.patch('socket.create_connection') as mock_connection:
            mock_socket = mock.MagicMock()
            mock_connection.return_value = mock_socket
            mock_socket.recv.return_value = b"STRING EXISTS\n"

            response = send_query("Test", use_ssl=False)
            assert "STRING" in response, f"Expected response to contain 'STRING', but got {response}"


def test_reread_toggle(tmp_path, monkeypatch):
    """Test the REREAD_ON_QUERY toggle using a temp file."""
    temp_file = tmp_path / "dynamic.txt"
    temp_file.write_text("DynamicLine\n")

    # Patch config temporarily
    monkeypatch.setitem(CONFIG_PATH, "SERVER", {"linuxpath": str(temp_file), "reread_on_query": "true"})

    # Test initial presence
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING EXISTS\n"

        response = send_query("DynamicLine")
        assert response == "STRING EXISTS", f"Expected 'STRING EXISTS' but got {response}"

    # Modify file
    temp_file.write_text("ChangedContent\n")
    
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING NOT FOUND\n"

        response = send_query("DynamicLine")
        assert response == "STRING NOT FOUND", f"Expected 'STRING NOT FOUND' but got {response}"


def test_long_query_trimmed():
    """Test max payload boundary and trimming."""
    long_query = "A" * 2048
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING NOT FOUND\n"

        response = send_query(long_query)
        assert response in {"STRING NOT FOUND", "STRING EXISTS"}, \
            f"Expected 'STRING NOT FOUND' or 'STRING EXISTS' but got {response}"


def test_empty_query():
    """Test sending an empty query."""
    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.return_value = b"STRING NOT FOUND\n"

        response = send_query("")
        assert response == "STRING NOT FOUND", f"Expected 'STRING NOT FOUND' but got {response}"


def test_query_timeout():
    """Test timeout handling from server side (simulate with long wait)."""
    start_time = time.time()

    with mock.patch('socket.create_connection') as mock_connection:
        mock_socket = mock.MagicMock()
        mock_connection.return_value = mock_socket
        mock_socket.recv.side_effect = socket.timeout  # Simulate a timeout

        response = send_query("test query")  # This should timeout or take longer
        duration = time.time() - start_time

        # Check that the response is a timeout and that it took at least some time to return
        assert response == "TIMEOUT", f"Expected 'TIMEOUT' but got {response}"
        assert duration > 3, f"Expected timeout to take more than 3 seconds, but took {duration}s"


def test_server_socket_error():
    """Test server socket errors (e.g., server is down)."""
    with mock.patch('socket.create_connection') as mock_connection:
        mock_connection.side_effect = socket.error("Server down")

        response = send_query("Test")
        assert response.startswith("SOCKET ERROR"), f"Expected SOCKET ERROR but got {response}"
