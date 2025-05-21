import pytest
from algorithms.kmp import kmp_search, is_word_boundary  # Replace 'your_module' with your actual file name

# --------------------
# Tests for is_word_boundary
# --------------------

def test_word_boundary_start_of_word():
    assert is_word_boundary(" test", 1) == True

def test_word_boundary_inside_word():
    assert is_word_boundary("test", 2) == False

def test_word_boundary_after_word():
    assert is_word_boundary("test ", 4) == True

def test_word_boundary_start_of_string():
    assert is_word_boundary("hello", 0) == True

def test_word_boundary_end_of_string():
    assert is_word_boundary("hello", 5) == True

def test_word_boundary_negative_index():
    assert is_word_boundary("text", -1) == False

def test_word_boundary_index_too_large():
    assert is_word_boundary("text", 6) == False

# --------------------
# Tests for kmp_search
# --------------------

def test_kmp_search_found_at_start():
    assert kmp_search("Find it fast", "Find") == (True, [0])

def test_kmp_search_found_in_middle():
    assert kmp_search("Now we test the match", "test") == (True, [7])

def test_kmp_search_found_at_end():
    assert kmp_search("End of line here", "here") == (True, [12])

def test_kmp_search_case_insensitive():
    assert kmp_search("WELCOME to the show", "welcome") == (True, [0])

def test_kmp_search_no_match():
    assert kmp_search("Nothing to see here", "missing") == (False, [])

def test_kmp_search_partial_word_should_not_match():
    assert kmp_search("There was a protest", "test") == (False, [])

def test_kmp_search_with_punctuation_boundaries():
    assert kmp_search("Find this: target!", "target") == (True, [11])

def test_kmp_search_with_newlines():
    assert kmp_search("Start\nmiddle\nend", "middle") == (True, [6])

def test_kmp_search_with_tabs():
    assert kmp_search("First\tsecond\tthird", "second") == (True, [6])

def test_kmp_search_multiple_occurrences():
    assert kmp_search("Here and here again", "here") == (True, [0])  # First match only

def test_kmp_search_empty_text():
    assert kmp_search("", "hello") == (False, [])

def test_kmp_search_empty_search_string():
    assert kmp_search("Text with words", "") == (False, [])

def test_kmp_search_pattern_longer_than_text():
    assert kmp_search("short", "muchlongerpattern") == (False, [])
