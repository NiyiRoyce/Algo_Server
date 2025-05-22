# Algoscriene Server

## Description

Algoscriene Server is a fully multithreaded TCP server designed for high-performance querying with SSL support. It supports unlimited concurrent client connections, offers configurable file paths, and ensures fast search performance even for large datasets.

### Key Features:
- ✅ **Fully Multithreaded TCP Server** with secure SSL support.
- ✅ Handles **unlimited concurrent client connections**.
- ✅ **Exact line matching** (no partial or fuzzy matches).
- ✅ Configurable file path via `config.ini`.
- ✅ Toggle `REREAD_ON_QUERY` mode for dynamic file content.
- ✅ **SSL Authentication** (configurable on/off).
- ✅ Benchmarking support for multiple algorithms.
- ✅ Handles large files (10K to 1M+ rows) with **sub-millisecond speed** (when cached).
- ✅ **systemd** service ready for Linux deployment.
- ✅ Fully **PEP8-compliant**, type-annotated, and unit-tested with `pytest`.
- ✅ Includes **performance reports** in PDF format.

## Installation

### Prerequisites:
- Python 3.8 or higher.
- All dependencies are listed in the `requirements.txt` file.

1. Unpack the zip file:
   ` cd Algoscriene-Server
   ```

2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate a self-signed certificate** for SSL support:
   You need to generate a `server.crt` and `server.key` for secure SSL connections. You can use Git to generate them as follows:
   ```bash
   mkdir -p certs
   git certs generate server.crt server.key
   ```

   Alternatively, you can create a certificate using OpenSSL:
   ```bash
   openssl req -x509 -newkey rsa:4096 -keyout certs/server.key -out certs/server.crt -days 365
   ```

4. **Configuring the Server**:
   The server configuration is handled through the `config.ini` file. You can modify settings like the host, port, file paths, and SSL configuration there.

### Example `config.ini`:
```ini
[SERVER]
host = 127.0.0.1
port = 65432
certfile = certs/server.crt
keyfile = certs/server.key
ssl_enabled = true
reread_on_query = true
linuxpath = data/200k.txt
timeout = 15

[CLIENT]
host = 127.0.0.1
port = 65432
ssl_enabled = true
```

Make sure to replace the values with the appropriate paths and configuration settings for your environment.

## Usage

To start the server:

1. Run the following command in the root directory:
   ```bash
   python server.py
   ```

   The server will start listening for connections on the IP address and port specified in the `config.ini`.

### Client Usage:
To interact with the server, the client uses a query string through the following command-line argument:

```bash
python client.py --query <query_string>
```

### Timeout:
- The server has a timeout of **15 seconds**, meaning it will wait for a connection before it fails.

### File Path:
- The server reads data from the file path defined in `linuxpath` in the `config.ini` file. This dataset is used for searching queries.

### SSL:
- SSL is enabled by default and is configurable through the `config.ini` file for both the server and client.

### Systemd Service:
- The server includes a systemd service file for Linux deployment, allowing it to run as a background daemon.

## Folder Structure

- **certs**: Contains the security certificates (`server.crt`, `server.key`).
- **algorithms**: Contains different algorithms for benchmarking.
- **services**: Contains the systemd service configuration for running the server as a background daemon on Linux.
- **report_generator**: Generates performance reports in PDF and PNG formats from benchmark results.
- **logs**: Server logs for debugging and performance tracking.
- **tests**: Contains unit tests for individual algorithms, ensuring functionality and integrity.

## Benchmarking

The server supports benchmarking of various algorithms. To benchmark the server, use the `benchmark.py` script. The script will compare the runtime of different algorithms with respect to the number of lines and query times.

After running the benchmark, a **JSON** file is generated that can be used to create performance reports in **PDF** and **PNG** formats.

## Testing

The project is fully unit tested using `pytest`. To run the tests:

```bash
pytest tests/
``
## Contact

For any questions or inquiries, please contact [niyi.py@gmail.com].
