import pytest
from algorithms.linear_search import search_linear  # Replace 'your_module' with the actual file/module name

def test_empty_text():
    assert search_linear("", "word") == (False, [])

def test_empty_search_string():
    assert search_linear("Some text here", "") == (False, [])

def test_search_string_longer_than_text():
    assert search_linear("short", "longersearchstring") == (False, [])

def test_search_string_not_found():
    assert search_linear("This is a simple test.", "missing") == (False, [])

def test_search_string_found_start():
    assert search_linear("Word at the beginning.", "Word") == (True, [0])

def test_search_string_found_middle():
    assert search_linear("This is a middle match test.", "middle") == (True, [10])

def test_search_string_found_end():
    assert search_linear("Ends with test", "test") == (True, [10])

def test_case_insensitive_match():
    assert search_linear("Case InSensitive Check", "insensitive") == (True, [5])

def test_partial_word_not_matched():
    assert search_linear("We are testing a protest case.", "test") == (False, [])

def test_word_with_punctuation():
    assert search_linear("Here it is: test!", "test") == (True, [12])

def test_word_surrounded_by_newlines():
    assert search_linear("First line\nsearch\nLast line", "search") == (True, [11])

def test_word_surrounded_by_tabs():
    assert search_linear("Before\ttarget\tafter", "target") == (True, [7])

def test_multiple_occurrences_only_first_returned():
    assert search_linear("Find it here and here", "here") == (True, [8])
