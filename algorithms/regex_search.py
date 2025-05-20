import re

def regex_search(text: str, search_string: str) -> bool:
    """
    Perform a case-insensitive regex search for the first whole-word match 
    of 'search_string' in the given text.

    Parameters:
        text (str): The text to search in.
        search_string (str): The string to search for.

    Returns:
        bool: True if a whole-word match is found, False otherwise.
    """
    if not search_string:
        return False

    # Build regex pattern for whole-word, case-insensitive match
    pattern = r'\b' + re.escape(search_string) + r'\b'
    regex = re.compile(pattern, re.IGNORECASE)

    return bool(regex.search(text))
