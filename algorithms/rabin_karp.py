def is_word_boundary(text: str, pos: int) -> bool:
    """
    Check if a position in the text is at a word boundary.
    """
    n = len(text)
    if pos < 0 or pos > n:
        return False
    if pos == 0:
        return pos < n and text[pos].isalnum()
    if pos == n:
        return text[pos - 1].isalnum()
    return (text[pos - 1].isalnum() and not text[pos].isalnum()) or \
           (not text[pos - 1].isalnum() and text[pos].isalnum())

def rabin_karp(text: str, search_string: str) -> tuple:
    """
    Perform a case-insensitive Rabin-Karp search for whole-word matches of 'search_string' in 'text'.

    Parameters:
        text (str): The text to search within.
        search_string (str): The string to search for.

    Returns:
        tuple: (bool, index) where:
               - bool is True if the search string is found as a whole word, False otherwise.
               - index is the index of the first occurrence as a list [i] if found, or an empty list [] if not found.
    """
    if not search_string or not text or len(search_string) > len(text):
        return False, []  # Return False and empty list if input is invalid or search string is longer than text

    # Case-insensitive search
    text_to_search = text.lower()
    pattern = search_string.lower()

    # Hash parameters
    d = 256
    q = 101989
    m = len(pattern)
    n = len(text_to_search)

    # Precompute h for use in hash rolling
    h = 1
    for _ in range(m - 1):
        h = (h * d) % q

    # Compute initial hashes for pattern and text (first m characters)
    pattern_hash = 0
    text_hash = 0
    for i in range(m):
        pattern_hash = (d * pattern_hash + ord(pattern[i])) % q
        text_hash = (d * text_hash + ord(text_to_search[i])) % q

    # Start searching using the Rabin-Karp algorithm
    for i in range(n - m + 1):
        # If the hashes match, check the actual substring
        if pattern_hash == text_hash:
            if text_to_search[i:i + m] == pattern:
                # Check if it's a whole word match (i.e., word boundaries)
                if is_word_boundary(text_to_search, i) and is_word_boundary(text_to_search, i + m):
                    return True, [i]  # Return True and the index in a list

        # Update the hash for the next window (rolling hash)
        if i < n - m:
            text_hash = (d * (text_hash - ord(text_to_search[i]) * h) + ord(text_to_search[i + m])) % q
            if text_hash < 0:
                text_hash += q

    return False, []  # Return False and an empty list if no match is found
