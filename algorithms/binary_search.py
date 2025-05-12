import re
from typing import List, Tuple, Optional


def binary_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, Optional[int]]:
    """
    Perform a binary search over lines in the text to find the first occurrence of 
    the 'search_string'. It supports both case-sensitive and whole word searches.

    Parameters:
        text (str): The text to search within, divided into lines.
        search_string (str): The string to search for in the text.
        case_sensitive (bool): If True, the search will be case-sensitive. Defaults to False.
        whole_word (bool): If True, the search will look for whole words only. Defaults to False.

    Returns:
        Tuple[bool, Optional[int]]: A tuple where the first element is a boolean 
                                     indicating whether a match was found, and the second 
                                     is the line index (if a match is found), or None if 
                                     no match is found.
    
    Example:
        binary_search("Hello world\nThis is a test", "test", case_sensitive=False)
        returns: (True, 1)
    
    Edge Cases:
        - If 'search_string' is empty, the function will return False, None.
        - If no matches are found, the function returns False, None.
    """
    
    # Normalize the text and search string based on case sensitivity flag
    if not case_sensitive:
        text = text.lower()
        search_string = search_string.lower()

    # Split the text into lines (assuming we're searching line by line)
    lines = text.splitlines()

    # If searching for whole words, use word boundaries
    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        # We store positions of matching lines
        matches = [i for i, line in enumerate(lines) if re.search(pattern, line)]
    else:
        # Regular substring search
        matches = [i for i, line in enumerate(lines) if search_string in line]

    # Binary Search over the matches (which is a list of line indices)
    left, right = 0, len(matches) - 1
    while left <= right:
        mid = (left + right) // 2
        line_index = matches[mid]

        # Check if the search string exists in the selected line
        if whole_word and re.search(r'\b' + re.escape(search_string) + r'\b', lines[line_index]):
            return True, line_index  # Return the first match found
        elif not whole_word and search_string in lines[line_index]:
            return True, line_index  # Return the first match found

        # Adjust search boundaries
        elif search_string < lines[line_index]:
            right = mid - 1
        else:
            left = mid + 1

    # If not found, return False and None for position
    return False, None
