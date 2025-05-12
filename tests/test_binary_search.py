import sys
import os
# Add the root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import pytest
from typing import Tuple, Optional
from  algorithms.binary_search import binary_search


@pytest.mark.parametrize(
    "text, search_string, case_sensitive, whole_word, expected",
    [
        # Regular cases
        ("Hello world\nThis is a test", "test", False, False, (True, 1)),
        ("Hello world\nThis is a test", "TEST", False, False, (True, 1)),
        ("Hello world\nThis is a test", "world", False, False, (True, 0)),
        ("Hello world\nThis is a test", "Test", True, False, (False, None)),
        ("Hello world\nThis is a test", "world", True, False, (True, 0)),
        ("Hello world\nThis is a test", "notfound", False, False, (False, None)),
        ("Hello world\nThis is a test", "test", False, True, (True, 1)),
        ("Hello world\nThis is a test", "This", False, True, (True, 1)),
        ("Hello world\nThis is a test", "test ", False, True, (False, None)),
        ("apple banana apple", "apple", False, False, (True, 0)),  # Repeated words
        ("apple banana apple", "banana", False, False, (True, 1)),
        ("apple banana apple", "banana", True, False, (True, 1)),
        ("apple banana apple", "banana", False, True, (True, 1)),  # Whole word search
        # Edge cases
        ("", "test", False, False, (False, None)),  # Empty text
        ("Hello", "", False, False, (False, None)),  # Empty search string
        ("Hello", "Hello", False, False, (True, 0)),  # Single word match
        ("apple", "apple", False, False, (True, 0)),  # Single line match
        ("apple", "banana", False, False, (False, None)),  # Single line no match
        # Case sensitivity
        ("apple Banana apple", "banana", True, False, (True, 1)),  # Case-sensitive search
        ("apple Banana apple", "banana", False, False, (True, 1)),  # Case-insensitive search
        ("apple Banana apple", "banana", True, False, (True, 1)),  # Case-sensitive search with full text match
        # Whole word search
        ("apple banana apple", "apple", False, True, (True, 0)),  # Whole word search
        ("apple banana apple", "apple", False, True, (True, 0)),  # Whole word search - repeated
        ("apple banana apple", "apple ", False, True, (False, None)),  # Whole word match fails for substring
        # Unicode and special characters
        ("naïve façade résumé", "naïve", False, False, (True, 0)),
        ("naïve façade résumé", "façade", False, False, (True, 1)),
        ("naïve façade résumé", "résumé", False, False, (True, 2)),
        ("apple🍏 banana🍌", "banana🍌", False, False, (True, 1)),  # Unicode characters
        # Performance test - large input text
        ("line" * 100000, "line", False, False, (True, 0)),  # Searching in a very large text
        # Special cases for word boundaries
        ("apple,banana", "banana", False, True, (True, 1)),  # Whole word boundary search
        ("applebanana", "banana", False, True, (False, None)),  # Not a whole word
        # Search string is part of a larger word
        ("thisisabigtest", "test", False, False, (True, 0)),  # Part of a word, not a whole word
        ("thisisabigtest", "bigtest", False, False, (True, 0)),  # Exact match of a larger word
    ]
)
def test_binary_search(
    text: str,
    search_string: str,
    case_sensitive: bool,
    whole_word: bool,
    expected: Tuple[bool, Optional[int]]
):
    """
    Test cases for the binary_search function.

    Parameters:
        text (str): The text to search within.
        search_string (str): The string to search for.
        case_sensitive (bool): Whether the search is case-sensitive.
        whole_word (bool): Whether to search for whole words only.
        expected (Tuple[bool, Optional[int]]): Expected result as a tuple of match found and line index.
    """
    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_empty_search_string():
    """
    Test case for an empty search string.
    """
    text = "apple banana apple"
    search_string = ""
    case_sensitive = False
    whole_word = False
    expected = (False, None)

    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_empty_text():
    """
    Test case for an empty text string.
    """
    text = ""
    search_string = "apple"
    case_sensitive = False
    whole_word = False
    expected = (False, None)

    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_case_sensitive_search():
    """
    Test case for case-sensitive search.
    """
    text = "apple Banana apple"
    search_string = "banana"
    case_sensitive = True
    whole_word = False
    expected = (True, 1)

    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_whole_word_search():
    """
    Test case for searching whole words only.
    """
    text = "apple banana apple"
    search_string = "apple"
    case_sensitive = False
    whole_word = True
    expected = (True, 0)

    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"


def test_binary_search_no_match():
    """
    Test case for no match found in binary search.
    """
    text = "apple banana apple"
    search_string = "grape"
    case_sensitive = False
    whole_word = False
    expected = (False, None)

    result = binary_search(text, search_string, case_sensitive, whole_word)
    assert result == expected, f"Expected {expected}, but got {result}"
