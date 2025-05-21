import pytest
from algorithms.rabin_karp import rabin_karp, is_word_boundary  # Replace 'your_module' with your actual file name

# --------------------
# Tests for is_word_boundary
# --------------------

def test_word_boundary_start_of_word():
    text = " test"
    assert is_word_boundary(text, 1) == True  # 't' starts a word

def test_word_boundary_inside_word():
    text = "test"
    assert is_word_boundary(text, 2) == False  # Inside 'test'

def test_word_boundary_after_word():
    text = "test "
    assert is_word_boundary(text, 4) == True  # Space after 't','e','s','t'

def test_word_boundary_start_of_string():
    text = "word"
    assert is_word_boundary(text, 0) == True  # Starts with word character

def test_word_boundary_end_of_string():
    text = "word"
    assert is_word_boundary(text, 4) == True  # Ends after 'd'

def test_invalid_position_negative():
    text = "test"
    assert is_word_boundary(text, -1) == False

def test_invalid_position_too_large():
    text = "test"
    assert is_word_boundary(text, 5) == False

# --------------------
# Tests for rabin_karp
# --------------------

def test_rabin_karp_found_start():
    result = rabin_karp("Start match is here", "Start")
    assert result == (True, [0])

def test_rabin_karp_found_middle():
    result = rabin_karp("We test the middle part", "middle")
    assert result == (True, [12])

def test_rabin_karp_found_end():
    result = rabin_karp("Look to the end for match", "match")
    assert result == (True, [20])

def test_rabin_karp_case_insensitive():
    result = rabin_karp("HeLLo World", "hello")
    assert result == (True, [0])

def test_rabin_karp_not_found():
    result = rabin_karp("This is a simple test", "missing")
    assert result == (False, [])

def test_rabin_karp_partial_word_no_match():
    result = rabin_karp("Testing partial match", "test")
    assert result == (False, [])

def test_rabin_karp_with_punctuation():
    result = rabin_karp("This is: test!", "test")
    assert result == (True, [9])

def test_rabin_karp_newline_boundary():
    result = rabin_karp("First line\nsearch\nlast line", "search")
    assert result == (True, [11])

def test_rabin_karp_tab_boundary():
    result = rabin_karp("Before\ttarget\tafter", "target")
    assert result == (True, [7])

def test_rabin_karp_multiple_occurrences():
    result = rabin_karp("Match here and here", "here")
    assert result == (True, [6])  # Only first occurrence

def test_rabin_karp_empty_search_string():
    result = rabin_karp("Any text here", "")
    assert result == (False, [])

def test_rabin_karp_search_string_longer_than_text():
    result = rabin_karp("short", "thisiswaytoolong")
    assert result == (False, [])

def test_rabin_karp_empty_text():
    result = rabin_karp("", "test")
    assert result == (False, [])
