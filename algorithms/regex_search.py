import re
from typing import List, Tuple, Optional

def regex_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, Optional[int]]:
    """
    Perform a regex search over lines in the text to find the first occurrence of 
    the 'search_string'. Supports case sensitivity and whole word search.
    """

    if not search_string:
        return False, None

    lines = text.splitlines()

    # Word boundary matching only makes sense for alphanumeric strings
    # If the search_string includes non-word characters, we disable it
    if whole_word and not re.fullmatch(r'\w+', search_string):
        print("⚠️  Whole-word matching disabled due to special characters in the search string.")
        whole_word = False

    # Build regex pattern
    pattern = re.escape(search_string)
    if whole_word:
        pattern = r'\b' + pattern + r'\b'

    flags = 0 if case_sensitive else re.IGNORECASE
    regex = re.compile(pattern, flags)

    for i, line in enumerate(lines):
        if regex.search(line):
            return True, i

    return False, None
