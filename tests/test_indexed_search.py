import pytest
from algorithms.Indexed_search import indexed_search  # Replace with actual import

def test_empty_text():
    result = indexed_search("", "search")
    assert result == (False, []), "Expected (False, []) when text is empty"

def test_empty_search_string():
    result = indexed_search("This is some text.", "")
    assert result == (False, []), "Expected (False, []) when search string is empty"

def test_search_string_not_found():
    text = "This is a line of text.\nHere is another line."
    search_string = "missing"
    result = indexed_search(text, search_string)
    assert result == (False, []), f"Expected (False, []) when '{search_string}' is not found"

def test_search_string_found_first_line():
    text = "This is a line of text.\nHere is another line."
    search_string = "line"
    result = indexed_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) when 'line' is found at index 10 in the first line"

def test_search_string_found_second_line():
    text = "This is a line of text.\nHere is another line."
    search_string = "another"
    result = indexed_search(text, search_string)
    assert result == (True, [32]), "Expected (True, [32]) when 'another' is found at index 36 in the second line"


def test_case_insensitive_search():
    text = "This is a line of text.\nHere is another line."
    search_string = "LINE"
    result = indexed_search(text, search_string)
    assert result == (True, [10]), "Expected (True, [10]) for case-insensitive search"

def test_search_string_with_word_boundaries():
    text = "There are several tests in this text."
    search_string = "test"
    result = indexed_search(text, search_string)
    # We expect (False, []) because 'test' does not match 'tests' as a whole word.
    assert result == (False, []), "Expected (False, []) because 'test' is not found as a whole word"

def test_search_string_with_partial_word_match():
    text = "There are several tests in this text."
    search_string = "testi"
    result = indexed_search(text, search_string)
    assert result == (False, []), "Expected (False, []) when 'testi' is found but doesn't match a whole word"

def test_search_string_at_end_of_text():
    text = "Here is the last line of text"
    search_string = "text"
    result = indexed_search(text, search_string)
    assert result == (True, [25]), "Expected (True, [25]) when 'text' is found at index 25 at the end of the text"



def test_search_string_found_first_line_with_punctuation():
    text = "The quick brown fox."
    search_string = "fox"
    result = indexed_search(text, search_string)
    # The index of "fox" should be 16, because it's at position 16 in the string
    assert result == (True, [16]), "Expected (True, [16]) when 'fox' is found at index 16 in the first line"

if __name__ == "__main__":
    pytest.main()
