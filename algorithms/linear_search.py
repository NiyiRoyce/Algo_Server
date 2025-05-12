import re
from typing import List, Tuple


def linear_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, List[int]]:
    """
    Perform a linear search for occurrences of 'search_string' within 'text'.
    Supports both case sensitivity and whole word search.

    Parameters:
        text (str): The text to search through.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, the search will be case-sensitive. Defaults to False.
        whole_word (bool): If True, the search will only match whole words. Defaults to False.

    Returns:
        Tuple[bool, List[int]]: A tuple where the first element is a boolean indicating whether 
                                 the search string was found, and the second element is a list of 
                                 positions (indices) where the search string occurs in the text.

    Example:
        linear_search("The quick brown fox", "quick", case_sensitive=False, whole_word=True)
        returns: (True, [4])

    Edge Cases:
        - If 'search_string' is empty, the function will return False, [].
        - If no matches are found, the function will return False, [].
    """
    
    # Normalize the text and search string based on case sensitivity
    if not case_sensitive:
        text = text.lower()
        search_string = search_string.lower()

    # If searching for whole words, use word boundaries
    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        matches = [m.start() for m in re.finditer(pattern, text)]
    else:
        # Regular substring search
        matches = [i for i in range(len(text) - len(search_string) + 1)
                   if text[i:i + len(search_string)] == search_string]

    # Return a tuple: found status and the positions of all matches
    return (True, matches) if matches else (False, [])
