import sys
import os

# Add the root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from typing import Tuple, List
from algorithms.kmp import kmp_search


@pytest.mark.parametrize(
    "text, search_string, case_sensitive, whole_word, expected",
    [
        # Regular cases
        ("ababcababcabc", "abc", False, False, (True, [2, 7, 10])),
        ("ababcababcabc", "abc", True, False, (True, [2, 7, 10])),
        ("Hello world, this is a test.", "test", False, False, (True, [20])),
        ("Hello world, this is a test.", "world", False, False, (True, [6])),
        ("Hello world, this is a test.", "test", True, False, (True, [20])),
        ("apple banana apple", "banana", False, False, (True, [6])),
        ("apple banana apple", "banana", True, False, (True, [6])),
        # Whole word search
        ("apple banana apple", "apple", False, True, (True, [0, 12])),
        ("apple banana apple", "banana", False, True, (True, [6])),
        ("applebanana", "banana", False, True, (False, [])),
        # Edge cases
        ("", "test", False, False, (False, [])),  # Empty text
        ("Hello", "", False, False, (False, [])),  # Empty search string
        ("Hello", "Hello", False, False, (True, [0])),  # Single word match
        ("apple", "apple", False, False, (True, [0])),  # Single line match
        ("apple", "banana", False, False, (False, [])),  # Single line no match
        # Case sensitivity
        ("apple Banana apple", "banana", True, False, (True, [6])),  # Case-sensitive search
        ("apple Banana apple", "banana", False, False, (True, [6])),  # Case-insensitive search
        ("apple Banana apple", "banana", True, False, (True, [6])),  # Case-sensitive search with full text match
        # Unicode and special characters
        ("naïve façade résumé", "naïve", False, False, (True, [0])),
        ("naïve façade résumé", "façade", False, False, (True, [6])),
        ("naïve façade résumé", "résumé", False, False, (True, [13])),
        ("apple🍏 banana🍌", "banana🍌", False, False, (True, [6])),  # Unicode characters
        # Performance test - large input text
        ("line" * 100000, "line", False, False, (True, [i * 4 for i in range(100000)])),  # Searching in a very large text
        # Special cases for word boundaries
        ("apple,banana", "banana", False, True, (True, [6])),  # Whole word boundary search
        ("applebanana", "banana", False, True, (False, [])),  # Not a whole word
        # Search string is part of a larger word
        ("thisisabigtest", "test", False, False, (True, [10])),  # Part of a word, not a whole word
        ("thisisabigtest", "bigtest", False, False, (True, [6])),  # Exact match of a larger word
    ]
)
def test_kmp_search(
    text: str,
    search_string: str,
    case_sensitive: bool,
    whole_word: bool,
    expected: Tuple[bool, List[int]]
):
    """
    Test cases for the kmp_search function.

    Parameters:
        text (str): The text to search within.
        search_string (str): The string to search for.
        case_sensitive (bool): Whether the search is case-sensitive.
        whole_word (bool): Whether to search for whole words only.
        expected (Tuple[bool, List[int]]): Expected result as a tuple of match found and list of starting indices.
    """
    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_empty_search_string():
    """
    Test case for an empty search string.
    """
    text = "apple banana apple"
    search_string = ""
    case_sensitive = False
    whole_word = False
    expected = (False, [])

    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_empty_text():
    """
    Test case for an empty text string.
    """
    text = ""
    search_string = "apple"
    case_sensitive = False
    whole_word = False
    expected = (False, [])

    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_case_sensitive_search():
    """
    Test case for case-sensitive search.
    """
    text = "apple Banana apple"
    search_string = "banana"
    case_sensitive = True
    whole_word = False
    expected = (True, [6])

    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_whole_word_search():
    """
    Test case for searching whole words only.
    """
    text = "apple banana apple"
    search_string = "apple"
    case_sensitive = False
    whole_word = True
    expected = (True, [0, 12])

    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_binary_search_no_match():
    """
    Test case for no match found in KMP search.
    """
    text = "apple banana apple"
    search_string = "grape"
    case_sensitive = False
    whole_word = False
    expected = (False, [])

    result = kmp_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"
