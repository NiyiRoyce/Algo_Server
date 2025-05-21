import pytest
from algorithms.regex_search import regex_search  

def test_empty_text():
    text = ""
    search_string = "test"
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (False, []) for empty text"

def test_empty_search_string():
    text = "This is a line of text."
    search_string = ""
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (False, []) for empty search string"

def test_search_string_not_found():
    text = "This is a line of text."
    search_string = "apple"
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (False, []) when the search string is not found"

def test_search_string_found():
    text = "This is a line of text."
    search_string = "line"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'line' is found at index 10"

def test_case_insensitive_search():
    text = "This is a Line of text."
    search_string = "line"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) for case-insensitive match"

def test_search_with_multiple_words():
    text = "This is a line of text. Another line here."
    search_string = "line"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'line' is found at index 10 in the first line"

def test_search_at_end_of_text():
    text = "Here is the last line of text"
    search_string = "text"
    result = regex_search(text, search_string)
    assert result == (True, [25]), "Expected (True, [25]) when 'text' is found at the end"

def test_search_with_word_boundaries():
    text = "There are several tests in this text."
    search_string = "test"
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (false, []) when 'test' is not a whole word"

def test_partial_match_is_not_found():
    text = "This is a testing line."
    search_string = "test"
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (False, []) when 'test' is part of a larger word"

def test_word_boundary_after_match():
    text = "This is a test case."
    search_string = "test"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'test' is found at the beginning of the string"

def test_search_with_punctuation():
    text = "Hello, world!"
    search_string = "world"
    result = regex_search(text, search_string)
    assert result == (True, [7]), "Expected (True, [7]) when 'world' is found at index 7"

def test_search_for_special_characters():
    text = "This is a test (special) string."
    search_string = "(special)"
    result = regex_search(text, search_string)
    assert result == (False, []), "Expected (false, []) when '(special)' does not conform to regex word boundary: (special) is not an actual word"

def test_search_with_multiple_matches():
    text = "apple apple apple"
    search_string = "apple"
    result = regex_search(text, search_string)
    assert result == (True, [0]), "Expected (True, [0]) when 'apple' is found at index 0 (first occurrence)"

def test_search_at_line_break():
    text = "Line one.\nLine two."
    search_string = "two"
    result = regex_search(text, search_string)
    assert result == (True, [15]), "Expected (True, [15]) when 'two' is found at index 15 (after line break)"

def test_search_string_at_start_of_text():
    text = "Start of text."
    search_string = "Start"
    result = regex_search(text, search_string)
    assert result == (True, [0]), "Expected (True, [0]) when 'Start' is found at the start of the text"

def test_search_with_numbers():
    text = "The year is 2025."
    search_string = "2025"
    result = regex_search(text, search_string)
    assert result == (True, [12]), "Expected (True, [12]) when '2025' is found at index 12"

def test_search_for_whitespace():
    text = "This is a space test."
    search_string = "space"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'space' is found at index 10"

def test_search_with_newlines_in_text():
    text = "This is a test.\nSecond line has the word test."
    search_string = "test"
    result = regex_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'test' is found at index 10 in the first line"

def test_search_for_unicode_characters():
    text = "The emoji is 😊."
    search_string = "emoji"
    result = regex_search(text, search_string)
    assert result == (True, [4]), "Expected (True, [4]) when 'emoji' is found at index 4"
