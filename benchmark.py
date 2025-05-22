import time
import json
import os
from pathlib import Path
import configparser
from typing import Any, Callable, Dict, Tuple, Union, List
from memory_profiler import memory_usage

# === Import search algorithms ===
from algorithms.regex_search import regex_search
from algorithms.Indexed_search import indexed_search
from algorithms.kmp import kmp_search
from algorithms.linear_search import search_linear
from algorithms.rabin_karp import rabin_karp


def load_config(path: str = "config.ini") -> Dict[str, Any]:
    """
    Load the configuration from the 'config.ini' file.
    
    Parameters:
        path (str): The path to the config file. Defaults to "config.ini".
    
    Returns:
        dict: A dictionary containing the server configuration.
    
    Raises:
        ValueError: If the 'SERVER' section is missing in the config file.
    """
    config = configparser.ConfigParser()
    config.read(path)

    if not config.has_section("SERVER"):
        raise ValueError(f"Missing 'SERVER' section in config file: {path}")

    return {
        "server": {
            "host": config.get("SERVER", "host"),
            "port": config.getint("SERVER", "port"),
            "certfile": config.get("SERVER", "certfile"),
            "keyfile": config.get("SERVER", "keyfile"),
            "ssl_enabled": config.getboolean("SERVER", "ssl_enabled"),
            "linuxpath": config.get("SERVER", "linuxpath")  # Path to the file to search
        }
    }


def normalize_result(result: Any) -> Tuple[bool, Union[int, List[int]]]:
    """
    Normalize the result to consistently return whether the string was found or not.
    Handles various result types and formats them uniformly.
    
    Parameters:
        result (Any): The result from the search function, which could be in various formats.
    
    Returns:
        Tuple[bool, Union[int, List[int]]]: A tuple with:
            - bool: indicating whether the string was found or not.
            - int or List[int]: Position(s) of the match or `0` if not applicable.
    """
    if isinstance(result, bool):
        return result, 0

    if isinstance(result, tuple) and len(result) >= 1:
        found = result[0]

        if len(result) > 1 and isinstance(result[1], list):
            return found, result[1]

        return found, result[1] if isinstance(result[1], int) else 0

    if isinstance(result, list):
        return bool(result), result

    print(f"WARNING: Unexpected result format: {type(result)}, value: {result}")
    return False, 0


def read_subset_of_file(file_path: str, line_count: int) -> str:
    """
    Read the first `line_count` lines from the file.
    
    Parameters:
        file_path (str): The path to the file to read from.
        line_count (int): The number of lines to read from the file.
    
    Returns:
        str: The content of the file up to the specified line count.
    """
    with open(file_path, 'r', encoding="utf-8") as file:
        lines = [next(file) for _ in range(line_count)]
    return ''.join(lines)


def benchmark_mode(
    mode: str,
    search_func: Callable[[str, str], Union[bool, Tuple[bool, Union[int, List[int]]]]],
    file_path: str,
    search_string: str,
    runs: int = 5,
    line_count: int = 200000
) -> Dict[str, Any]:
    """
    Benchmarks a specific search function over multiple runs, profiling memory usage.
    
    Parameters:
        mode (str): The name of the mode/algorithm being tested.
        search_func (Callable): The search function to benchmark.
        file_path (str): The file path of the file to search in.
        search_string (str): The string to search for.
        runs (int): The number of benchmark runs. Defaults to 5.
        line_count (int): The number of lines to read from the file. Defaults to 200000.
    
    Returns:
        dict: A dictionary containing the benchmark results, including:
            - Average duration in seconds.
            - Average CPU time in seconds.
            - Memory usage in MB.
            - Whether the string was found and result size.
    """
    durations = []
    cpu_durations = []
    memory_usages = []
    final_result = None

    try:
        print(f"Running benchmark for {mode}...")

        file_content = read_subset_of_file(file_path, line_count)

        for _ in range(runs):
            cpu_start = time.process_time()
            start = time.time()

            mem_usage = memory_usage((search_func, (file_content, search_string)))
            memory_usages.append(max(mem_usage))

            result = search_func(file_content, search_string)

            end = time.time()
            cpu_end = time.process_time()

            durations.append(end - start)
            cpu_durations.append(cpu_end - cpu_start)
            final_result = result

    except Exception as e:
        print(f"ERROR: {mode} benchmark failed: {str(e)}")
        return {
            "mode": mode,
            "error": str(e),
            "average_duration_sec": None,
            "average_cpu_time_sec": None,
            "result_found": None,
            "result_size": None,
            "max_memory_usage_mb": None
        }

    found, positions = normalize_result(final_result)

    print(f"  - Result: {'Found' if found else 'Not found'}")
    print(f"  - Raw result: {final_result}")
    first_position = positions[0] if isinstance(positions, list) and positions else positions

    print(f"  - First Position: {first_position}")
    print(f"  - Average duration: {round(sum(durations) / runs, 6)} sec")
    print(f"  - Max memory usage: {max(memory_usages)} MB")

    return {
        "mode": mode,
        "average_duration_sec": round(sum(durations) / runs, 6),
        "average_cpu_time_sec": round(sum(cpu_durations) / runs, 6),
        "result_found": found,
        "result_size": len(positions),
        "first_position": first_position,
        "max_memory_usage_mb": max(memory_usages),
        "error": None,
        "raw_result": str(final_result)
    }


def run_all_benchmarks(search_string: str) -> None:
    """
    Runs the benchmark for all search algorithms and saves the results to a JSON file.
    
    Parameters:
        search_string (str): The string to search for.
    
    Returns:
        None
    """
    config = load_config()
    server_config = config["server"]
    source_file = server_config["linuxpath"]
    source_path = Path(source_file)

    if not source_path.exists():
        print(f"ERROR: File not found: {source_file}")
        return

    file_size = source_path.stat().st_size

    try:
        line_count = sum(1 for _ in open(source_file, encoding="utf-8"))
    except Exception as e:
        print(f"WARNING: Could not count lines: {e}")
        line_count = -1

    print(f"Benchmarking file: {source_file}")
    print(f"File size: {file_size} bytes")
    print(f"Line count: {line_count}")
    print(f"Search term: '{search_string}'")
    print("-" * 50)

    MODES = {
        "regex_search": regex_search,
        "indexed_search": indexed_search,
        "kmp_search": kmp_search,
        "linear_search": search_linear,
        "rabin_karp": rabin_karp
    }

    DEST_DIR = Path("json")
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE = DEST_DIR / "benchmark_logs.json"

    results = []

    file_sizes_to_test = [10000, 20000, 50000, 100000, 200000]

    for line_count in file_sizes_to_test:
        print(f"\nTesting with {line_count} lines:")
        for mode, func in MODES.items():
            print(f"\nBenchmarking mode: {mode}")
            result = benchmark_mode(mode, func, source_file, search_string, line_count=line_count)
            result["file_size_bytes"] = file_size
            result["line_count"] = line_count
            results.append(result)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    print(f"\n✅ Benchmarking complete. Results saved to {LOG_FILE}")
    
    print("\n=========== BENCHMARK SUMMARY ===========")
    print(f"{'Algorithm':<20} {'Found':<10} {'Time (sec)':<15} {'First Position':<15} {'Max Memory Usage (MB)'}")
    print("-" * 80)
    for result in results:
        found = "Yes" if result["result_found"] else "No"
        time_sec = f"{result['average_duration_sec']:.6f}" if result["average_duration_sec"] is not None else "Error"
        first_pos = result["first_position"] if result["first_position"] else "N/A"
        memory_usage = f"{result['max_memory_usage_mb']:.2f}" if result["max_memory_usage_mb"] else "N/A"
        print(f"{result['mode']:<20} {found:<10} {time_sec:<15} {first_pos:<15} {memory_usage}")


if __name__ == "__main__":
    try:
        search_term = input("Enter search string: ").strip()
        if not search_term:
            print("ERROR: Search string cannot be empty.")
        else:
            run_all_benchmarks(search_term)
    except KeyboardInterrupt:
        print("\nOperation was interrupted by the user.")
    except Exception as e:
        print(f"ERROR: An unexpected error occurred: {str(e)}")
