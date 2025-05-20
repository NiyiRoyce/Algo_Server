import re

def regex_search(text: str, search_string: str) -> tuple:
    """
    Perform a case-insensitive regex search for the first whole-word match 
    of 'search_string' in the given text.

    Parameters:
        text (str): The text to search in.
        search_string (str): The string to search for.

    Returns:
        tuple: (bool, index) where:
               - bool is True if a whole-word match is found, False otherwise.
               - index is the index of the first occurrence as a list [i] if found, or an empty list [] if not found.
    """
    if not search_string:
        return False, []  # Return False and an empty list if search string is empty

    # Build regex pattern for whole-word, case-insensitive match
    pattern = r'\b' + re.escape(search_string) + r'\b'
    regex = re.compile(pattern, re.IGNORECASE)

    match = regex.search(text)

    if match:
        return True, [match.start()]  # Return True and the index in a list
    else:
        return False, []  # Return False and an empty list if no match is found
