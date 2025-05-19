import re
from typing import Dict, List, Tuple

def hash_table_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, List[int]]:
    """
    Perform a search for a given 'search_string' in the provided 'text' using a hash table for 
    efficient lookup. Supports both whole word search and case sensitivity options.

    Parameters:
        text (str): The text to search through.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, the search will be case-sensitive. Defaults to False.
        whole_word (bool): If True, the search will only match whole words. Defaults to False.

    Returns:
        Tuple[bool, List[int]]: A tuple containing a boolean indicating if the search string 
                                 was found, and a list of positions (indices) where the 
                                 search string appears in the text.

    Example:
        hash_table_search("The quick brown fox jumps over the lazy dog", "the", case_sensitive=False, whole_word=True)
        returns: (True, [0, 7])

    Edge Cases:
        - If 'search_string' is empty, the function will return False, [].
        - If no matches are found, the function will return False, [].
    """
    
    # Early return for empty search string
    if not search_string:
        return (False, [])

    # Normalize the search string based on case sensitivity
    if not case_sensitive:
        search_string = search_string.lower()

    # Normalize whitespace (strip leading/trailing whitespace and reduce multiple spaces)
    search_string = re.sub(r'\s+', ' ', search_string.strip())

    # Split the text into words and track their positions
    words = text.split()
    
    # Initialize the hash table to store positions
    hash_table: Dict[str, List[int]] = {}

    for i, word in enumerate(words):
        # Normalize word based on case sensitivity
        normalized_word = word.lower() if not case_sensitive else word
        
        if whole_word:
            # Whole word search: check if the word matches exactly (not a substring)
            if normalized_word == search_string:
                if normalized_word not in hash_table:
                    hash_table[normalized_word] = []
                hash_table[normalized_word].append(i)
        else:
            # Regular substring search (find search_string within the word)
            if search_string in normalized_word:
                if normalized_word not in hash_table:
                    hash_table[normalized_word] = []
                hash_table[normalized_word].append(i)

    # Check if the search string exists in the hash table and return the positions of the matches
    if search_string in hash_table:
        return True, hash_table[search_string]
    else:
        return False, []
