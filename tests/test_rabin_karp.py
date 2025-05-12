import sys
import os
import unittest
import re
from typing import Tuple, List

# Add the root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def rabin_karp(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, List[int]]:
    """
    Rabin-Karp search for occurrences of 'search_string' in 'text'.

    Parameters:
        text (str): The input text.
        search_string (str): The string to search for.
        case_sensitive (bool): Whether the search is case sensitive.
        whole_word (bool): Whether to match whole words only.

    Returns:
        Tuple[bool, List[int]]: A tuple of (found: bool, match_indices: List[int]).
    """
    if len(search_string) == 0:
        return False, []  # Return False for an empty search string

    if len(search_string) > len(text):
        return False, []

    # Normalize both text and search_string based on case sensitivity
    if not case_sensitive:
        text = text.lower()
        search_string = search_string.lower()

    # Normalize whitespace (strip leading/trailing and reduce multiple spaces)
    search_string = re.sub(r'\s+', ' ', search_string.strip())
    text = re.sub(r'\s+', ' ', text.strip())  # Normalize the text as well

    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        matches = [m.start() for m in re.finditer(pattern, text)]
    else:
        m, n = len(search_string), len(text)
        d, q = 256, 101
        hash_pattern = 0
        hash_text = 0
        h = 1

        for i in range(m - 1):
            h = (h * d) % q

        for i in range(m):
            hash_pattern = (d * hash_pattern + ord(search_string[i])) % q
            hash_text = (d * hash_text + ord(text[i])) % q

        matches = []
        for i in range(n - m + 1):
            if hash_pattern == hash_text and text[i:i + m] == search_string:
                matches.append(i)
            if i < n - m:
                hash_text = (
                    d * (hash_text - ord(text[i]) * h) + ord(text[i + m])
                ) % q
                if hash_text < 0:
                    hash_text += q

    return bool(matches), matches


class TestRabinKarp(unittest.TestCase):
    """
    Test suite for the rabin_karp function.
    """

    def test_exact_match(self):
        self.assertEqual(
            rabin_karp("hello world", "hello"),
            (True, [0])
        )

    def test_case_insensitive(self):
        self.assertEqual(
            rabin_karp("Hello World", "hello", case_sensitive=False),
            (True, [0])
        )

    def test_case_sensitive(self):
        self.assertEqual(
            rabin_karp("Hello World", "hello", case_sensitive=True),
            (False, [])
        )

    def test_multiple_occurrences(self):
        self.assertEqual(
            rabin_karp("abc abc abc", "abc"),
            (True, [0, 4, 8])
        )

    def test_whole_word_true(self):
        self.assertEqual(
            rabin_karp("find me in meandering", "me", whole_word=True),
            (True, [5])
        )

    def test_whole_word_false(self):
        self.assertEqual(
            rabin_karp("find me in meandering", "me", whole_word=False),
            (True, [5, 11])
        )

    def test_no_match(self):
        self.assertEqual(
            rabin_karp("this is a test", "absent"),
            (False, [])
        )

    def test_empty_search_string(self):
        self.assertEqual(
            rabin_karp("non-empty text", ""),
            (False, [])
        )

    def test_empty_text(self):
        self.assertEqual(
            rabin_karp("", "something"),
            (False, [])
        )

    def test_search_string_longer_than_text(self):
        self.assertEqual(
            rabin_karp("short", "a very long search string"),
            (False, [])
        )

    def test_whitespace_normalization(self):
        self.assertEqual(
            rabin_karp("this   has   irregular    spacing", "has irregular", whole_word=False),
            (True, [5])
        )

    def test_unicode_support(self):
        self.assertEqual(
            rabin_karp("café au lait", "Café", case_sensitive=False),
            (True, [0])
        )

    def test_partial_word_not_whole(self):
        self.assertEqual(
            rabin_karp("concatenation", "cat", whole_word=True),
            (False, [])
        )

    def test_partial_word_allow_substring(self):
        self.assertEqual(
            rabin_karp("concatenation", "cat", whole_word=False),
            (True, [3])
        )


if __name__ == '__main__':
    unittest.main()
