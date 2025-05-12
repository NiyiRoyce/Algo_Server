import time
import json
from pathlib import Path
import configparser
import random

# Import necessary search algorithms from the 'algorithms' module
from algorithms.binary_search import binary_search
from algorithms.hash_table import hash_table_search
from algorithms.kmp import kmp_search
from algorithms.linear_search import linear_search
from algorithms.rabin_karp import rabin_karp

# Load configuration
def load_config(path="config.ini"):
    config = configparser.ConfigParser()
    config.read(path)
    return {
        "server": {
            "host": config.get("SERVER", "host"),
            "port": config.getint("SERVER", "port"),
            "certfile": config.get("SERVER", "certfile"),
            "keyfile": config.get("SERVER", "keyfile"),
            "ssl_enabled": config.getboolean("SERVER", "ssl_enabled"),
            "linuxpath": config.get("SERVER", "linuxpath")  # Read linuxpath
        }
    }

config = load_config()
server_config = config["server"]

# Mapping of mode names to their handler functions
MODES = {
    "binary_search": binary_search,
    "hash_table_search": hash_table_search,
    "kmp_search": kmp_search,
    "linear_search": linear_search,
    "rabin_karp": rabin_karp
}

# Read the source file from the config
SOURCE_FILE = Path(server_config["linuxpath"])  # Use linuxpath from the config
DEST_DIR = Path("json")  # JSON folder in the root directory
LOG_FILE = DEST_DIR / "benchmark_logs.json"  # Store the JSON result file here

def load_data(file_path):
    """
    Utility function to load the data from a file.
    We are reading the file line by line to search the content in algorithms.
    """
    with open(file_path, "r") as file:
        return file.read()  # Read the entire content of the file

def benchmark_mode(mode: str, search_func, search_string):
    start_time = time.time()  # Start timestamp

    dest_path = DEST_DIR / f"{mode}_output.txt"
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        # Load the data from the source file (the content of the file)
        data = load_data(SOURCE_FILE)

        # Execute the search function with the correct parameters (data and search string)
        search_result = search_func(data, search_string)
    except Exception as e:
        return {
            "mode": mode,
            "error": str(e),
            "start_timestamp": start_time,
            "end_timestamp": time.time(),
            "duration_sec": None,
            "result_size_bytes": None,
            "result": None
        }

    end_time = time.time()  # End timestamp
    duration = round(end_time - start_time, 4)  # Duration calculation

    result_size = len(search_result) if search_result else 0  # Assuming search results return an object (e.g., list or string)

    return {
        "mode": mode,
        "start_timestamp": start_time,
        "end_timestamp": end_time,
        "duration_sec": duration,
        "original_size_bytes": SOURCE_FILE.stat().st_size,
        "result_size_bytes": result_size,
        "result": search_result
    }

def run_all_benchmarks(search_string):
    results = []

    for mode, func in MODES.items():
        print(f"Benchmarking mode: {mode}")
        try:
            result = benchmark_mode(mode, func, search_string)
            results.append(result)
        except Exception as e:
            results.append({
                "mode": mode,
                "error": str(e)
            })

    # Ensure the destination folder exists
    DEST_DIR.mkdir(parents=True, exist_ok=True)

    # Save the results to the log file in the json folder
    with open(LOG_FILE, "w") as f:
        json.dump(results, f, indent=4)

    print(f"\n✅ Benchmarking complete. Results saved to {LOG_FILE}")

if __name__ == "__main__":
    # In real-world use, this value should come from client.py
    search_string = "your_search_term"  # Example: "data to search for"
    run_all_benchmarks(search_string)
