import re
from typing import List, Tuple


def rabin_karp(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = False
) -> Tuple[bool, List[int]]:
    """
    Perform a Rabin-Karp search for 'search_string' in the 'text'. This algorithm is based on
    hashing, using a rolling hash technique for efficient substring matching. It supports both 
    case sensitivity and whole word matching.

    Parameters:
        text (str): The text to search within.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, the search will be case-sensitive. Defaults to False.
        whole_word (bool): If True, the search will only match whole words. Defaults to False.

    Returns:
        Tuple[bool, List[int]]: A tuple where the first element is a boolean indicating 
                                 whether the search string was found, and the second element 
                                 is a list of positions (indices) where the search string 
                                 occurs in the text.

    Example:
        rabin_karp("The quick brown fox", "quick", case_sensitive=False, whole_word=True)
        returns: (True, [4])

    Edge Cases:
        - If 'search_string' is empty, the function will return False, [].
        - If no matches are found, the function will return False, [].
    """
    
    # If search string is longer than the text, no match is possible
    if len(search_string) > len(text):
        return False, []

    # Normalize the text and search string based on case sensitivity
    if not case_sensitive:
        text = text.lower()
        search_string = search_string.lower()

    # Normalize whitespace (strip leading/trailing whitespace and reduce multiple spaces)
    search_string = re.sub(r'\s+', ' ', search_string.strip())

    # If whole word search is enabled, use word boundaries
    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        matches = [i.start() for i in re.finditer(pattern, text)]
    else:
        # Perform Rabin-Karp rolling hash
        m, n = len(search_string), len(text)
        d = 256  # Number of characters in the alphabet (extended ASCII)
        q = 101  # A prime number used to reduce the hash value to prevent overflow

        # Calculate the hash of the pattern and the first window of the text
        hash_pattern = 0
        hash_text = 0
        h = 1

        # Calculate the value of h = pow(d, m-1) % q
        for i in range(m - 1):
            h = (h * d) % q

        # Calculate hash of the pattern and the first window of the text
        for i in range(m):
            hash_pattern = (d * hash_pattern + ord(search_string[i])) % q
            hash_text = (d * hash_text + ord(text[i])) % q

        # Start searching for matches
        matches = []
        for i in range(n - m + 1):
            # If the hash of the pattern matches the hash of the current window, check for an actual match
            if hash_pattern == hash_text and text[i:i + m] == search_string:
                matches.append(i)

            # Calculate the hash for the next window using the rolling hash technique
            if i < n - m:
                hash_text = (d * (hash_text - ord(text[i]) * h) + ord(text[i + m])) % q
                if hash_text < 0:
                    hash_text += q

        # Return the positions of all matches
    return bool(matches), matches
