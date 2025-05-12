import sys
import os
# Add the root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from benchmark import benchmark_mode, run_all_benchmarks, load_config
import pytest
from unittest.mock import patch, Mock, ANY
from benchmark import benchmark_mode, run_all_benchmarks, load_config
from algorithms.linear_search import linear_search
from algorithms.binary_search import binary_search
from algorithms.kmp import kmp_search
from algorithms.hash_table import hash_table_search
from algorithms.rabin_karp import rabin_karp

# ----------------------
# Fixture: Mock load_config properly
# ----------------------

@pytest.fixture
def mock_load_config():
    mock_config = {
        "server": {
            "host": "127.0.0.1",
            "port": 65432,
            "certfile": "certs/server.crt",
            "keyfile": "certs/server.key",
            "ssl_enabled": False,
            "linuxpath": "data/200k.txt"
        }
    }
    with patch("benchmark.load_config", return_value=mock_config):
        yield mock_config

# ----------------------
# Test: load_config returns expected structure
# ----------------------

def test_load_config_success(mock_load_config):
    config = load_config("config.ini")
    assert config["server"]["host"] == "127.0.0.1"
    assert config["server"]["port"] == 65432
    assert config["server"]["linuxpath"] == "data/200k.txt"
    assert config["server"]["ssl_enabled"] is False

# ----------------------
# Test: benchmark_mode success
# ----------------------

def test_benchmark_mode_success():
    search_string = "search_term"

    with patch("benchmark.load_data", return_value="sample text to search for"):
        mock_search = Mock(return_value=(True, [10]))
        result = benchmark_mode("binary_search", mock_search, search_string)

        assert result["mode"] == "binary_search"
        assert result["result"] == (True, [10])
        assert "duration_sec" in result
        assert result["result_size_bytes"] > 0

# ----------------------
# Test: benchmark_mode handles errors gracefully
# ----------------------

def test_benchmark_mode_error_handling():
    search_string = "not_found"

    with patch("benchmark.load_data", side_effect=Exception("File not found")):
        result = benchmark_mode("binary_search", binary_search, search_string)

        assert result["mode"] == "binary_search"
        assert result["result"] is None
        assert result["error"] == "File not found"

# ----------------------
# Test: run_all_benchmarks writes JSON output
# ----------------------

def test_run_all_benchmarks_creates_json():
    search_string = "benchmark"

    with patch("builtins.print"), \
         patch("json.dump") as mock_dump, \
         patch("benchmark.load_data", return_value="benchmarking text"):
        run_all_benchmarks(search_string)

        mock_dump.assert_called_once_with(ANY, ANY, indent=4)

# ----------------------
# Parametrized Test: each search algorithm
# ----------------------

@pytest.mark.parametrize("algorithm, expected", [
    (binary_search, (True, [10])),
    (linear_search, (True, [15])),
    (kmp_search, (True, [5])),
    (hash_table_search, (True, [20])),
    (rabin_karp, (True, [25])),
])
def test_each_algorithm_benchmark(algorithm, expected):
    search_string = "sample"

    with patch("benchmark.load_data", return_value="sample text to search for"):
        mock_func = Mock(return_value=expected)
        result = benchmark_mode(algorithm.__name__, mock_func, search_string)

        assert result["mode"] == algorithm.__name__
        assert result["result"] == expected
        assert result["duration_sec"] is not None
