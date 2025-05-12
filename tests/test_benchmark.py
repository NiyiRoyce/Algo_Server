import json
from unittest.mock import patch, mock
import pytest
from benchmark import load_config, benchmark_mode, run_all_benchmarks, MODES, linear_search, binary_search, kmp_search, hash_table_search, rabin_karp

# Mock the configuration file content for load_config
@pytest.fixture
def mock_load_config():
    config_data = {
        "server": {
            "host": "127.0.0.1",
            "port": 65432,
            "certfile": "certs/server.crt",
            "keyfile": "certs/server.key",
            "ssl_enabled": False,
            "linuxpath": "data/200k.txt"
        }
    }
    
    with patch('benchmark.configparser.ConfigParser') as mock_config_parser:
        mock_instance = mock_config_parser.return_value
        mock_instance.get.return_value = config_data["server"]["host"]
        mock_instance.getint.return_value = config_data["server"]["port"]
        mock_instance.getboolean.return_value = config_data["server"]["ssl_enabled"]
        yield mock_instance

# Test that the load_config function works correctly
def test_load_config(mock_load_config):
    config = load_config("config.ini")
    assert config["server"]["host"] == "127.0.0.1"
    assert config["server"]["port"] == 65432
    assert config["server"]["ssl_enabled"] is False
    assert config["server"]["linuxpath"] == "data/200k.txt"

# Test benchmarking results for all modes
def test_run_all_benchmarks():
    search_string = "search_term"
    
    # Mocking external function calls
    with patch("builtins.print"), patch("json.dump") as mock_dump, patch("benchmark.load_data", return_value="sample text to search for"):
        run_all_benchmarks(search_string)
        
        # Ensure json.dump was called correctly with the result
        mock_dump.assert_called_once_with(
            mock.ANY,  # Use mock.ANY to match any argument
            mock.ANY,
            indent=4
        )

# Test the benchmark_mode function (for a single search function)
def test_benchmark_mode():
    search_string = "search_term"
    
    # Mocking file reading, search function, and other external functions
    with patch("builtins.print"), patch("benchmark.load_data", return_value="sample text to search for"), patch("benchmark.binary_search") as mock_binary_search:
        mock_binary_search.return_value = (True, [10])  # Mock a return value for binary_search
        result = benchmark_mode("binary_search", binary_search, search_string)
        
        assert result["mode"] == "binary_search"
        assert "start_timestamp" in result
        assert "end_timestamp" in result
        assert result["duration_sec"] is not None
        assert result["result"] == (True, [10])

# Test the benchmark for different search algorithms
@pytest.mark.parametrize("search_algorithm, expected_result", [
    (binary_search, (True, [10])),
    (linear_search, (True, [15])),
    (kmp_search, (True, [5])),
    (hash_table_search, (True, [20])),
    (rabin_karp, (True, [25]))
])
def test_benchmark_for_algorithms(search_algorithm, expected_result):
    search_string = "sample"
    
    # Mock the behavior of each algorithm and file reading
    with patch("benchmark.load_data", return_value="sample text to search for"), patch("benchmark.{}".format(search_algorithm.__name__)) as mock_search:
        mock_search.return_value = expected_result
        result = benchmark_mode(search_algorithm.__name__, search_algorithm, search_string)
        
        assert result["mode"] == search_algorithm.__name__
        assert result["result"] == expected_result

# Test if all modes produce results and write them to a JSON file
def test_all_modes_benchmark_results():
    search_string = "benchmark_test"
    
    # Mocking the print and json.dump for validation
    with patch("builtins.print"), patch("json.dump") as mock_dump, patch("benchmark.load_data", return_value="text for benchmarking"):
        run_all_benchmarks(search_string)
        mock_dump.assert_called_once_with(mock.ANY, mock.ANY, indent=4)

# Test case for handling errors when running the benchmark
def test_benchmark_mode_error_handling():
    search_string = "invalid_search"
    
    # Simulate an error in load_data function
    with patch("benchmark.load_data", side_effect=Exception("File not found")):
        result = benchmark_mode("binary_search", binary_search, search_string)
        assert result["error"] == "File not found"
        assert result["mode"] == "binary_search"
        assert result["result"] is None
