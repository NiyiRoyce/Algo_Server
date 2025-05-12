import sys
import os

# Add the root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import re
from typing import Tuple, List


def hash_table_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, List[int]]:
    """
    Perform a hash table search for 'search_string' in 'text'.
    Uses a hash table (dictionary) to track word occurrences, considering
    case sensitivity and whole word matching.

    Parameters:
        text (str): The input text to search within.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, the search is case-sensitive. Defaults to False.
        whole_word (bool): If True, the search matches only whole words. Defaults to False.

    Returns:
        Tuple[bool, List[int]]: A tuple of (found: bool, match_indices: List[int]).
    """
    if not case_sensitive:
        search_string = search_string.lower()

    # Normalize whitespace (strip leading/trailing whitespace and reduce multiple spaces)
    search_string = re.sub(r'\s+', ' ', search_string.strip())

    # Split the text into words
    words = text.split()

    # If whole word search is enabled, use word boundaries
    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        hash_table = {}
        for i, word in enumerate(words):
            word = word.lower() if not case_sensitive else word
            if re.search(pattern, word):
                if word not in hash_table:
                    hash_table[word] = []
                hash_table[word].append(i)
    else:
        # Regular substring search
        hash_table = {}
        for i, word in enumerate(words):
            word = word.lower() if not case_sensitive else word
            if word == search_string:
                if word not in hash_table:
                    hash_table[word] = []
                hash_table[word].append(i)

    if search_string in hash_table:
        return True, hash_table[search_string]
    else:
        return False, []


# Test suite using pytest

@pytest.mark.parametrize(
    "text, search_string, case_sensitive, whole_word, expected_found, expected_positions",
    [
        # Test exact match with case-insensitive search
        ("hello world", "hello", False, False, True, [0]),

        # Test exact match with case-sensitive search
        ("hello world", "hello", True, False, True, [0]),

        # Test case where search string is not found
        ("hello world", "abc", False, False, False, []),

        # Test multiple occurrences of the search string
        ("hello hello hello world", "hello", False, False, True, [0, 1, 2]),

        # Test whole word search with case-insensitive
        ("find me in meandering", "me", False, True, True, [5]),

        # Test whole word search with case-sensitive
        ("find me in meandering", "me", True, True, True, [5]),

        # Test search string that occurs as a substring but not as a whole word
        ("find me in meandering", "me", False, True, False, []),

        # Test whole word search with leading/trailing spaces
        ("   find me in    meandering    ", "me", False, True, True, [5]),

        # Test case-insensitive search for Unicode characters
        ("café au lait", "café", False, False, True, [0]),

        # Test empty search string
        ("this is a test", "", False, False, False, []),

        # Test empty text
        ("", "test", False, False, False, []),

        # Test search string longer than the text
        ("short", "a very long search string", False, False, False, []),

        # Test with whitespace normalization
        ("this   has   irregular    spacing", "has irregular", False, False, True, [5]),

        # Test searching for partial word when whole_word is True
        ("concatenation", "cat", False, True, False, []),

        # Test searching for partial word when whole_word is False
        ("concatenation", "cat", False, False, True, [3]),

        # Test exact match of the whole word, case-sensitive
        ("The quick brown fox", "fox", True, True, True, [3]),

        # Test exact match of the whole word, case-insensitive
        ("The quick brown fox", "fox", False, True, True, [3]),

        # Test searching with multiple spaces in the search string
        ("this has irregular spacing", "has irregular", False, False, True, [5]),

        # Test case-insensitive search for capitalized words
        ("This is a Simple Test", "simple", False, False, True, [3]),

    ]
)
def test_hash_table_search(text, search_string, case_sensitive, whole_word, expected_found, expected_positions):
    """
    Test the hash_table_search function with a variety of test cases.

    Parameters:
        text (str): The input text.
        search_string (str): The string to search for.
        case_sensitive (bool): Whether the search is case sensitive.
        whole_word (bool): Whether to match whole words only.
        expected_found (bool): Expected result indicating if the string is found.
        expected_positions (list): Expected list of positions where the string is found.
    """
    found, positions = hash_table_search(text, search_string, case_sensitive, whole_word)
    
    # Assert the result matches the expected outcome
    assert found == expected_found, f"Expected found={expected_found}, but got found={found}"
    assert positions == expected_positions, f"Expected positions={expected_positions}, but got positions={positions}"

