from typing import List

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

def kmp_search(text: str, search_string: str) -> tuple:
    """
    Perform a case-insensitive whole-word KMP search.

    Parameters:
        text (str): The text in which to search for the 'search_string'.
        search_string (str): The string to search for.

    Returns:
        tuple: (bool, index) where:
               - bool is True if a whole-word match is found, False otherwise.
               - index is the index of the first occurrence as a list [i] if found, or an empty list [] if not found.
    """
    if not text or not search_string or len(search_string) > len(text):
        return False, []  # Return False and an empty list if input is invalid or search string is longer than text

    # Normalize both text and pattern
    text_to_search = text.lower()
    pattern = search_string.lower()

    def compute_lps(pattern: str) -> List[int]:
        lps = [0] * len(pattern)
        length = 0
        i = 1
        while i < len(pattern):
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        return lps

    lps = compute_lps(pattern)
    i = j = 0
    n = len(text_to_search)
    m = len(pattern)

    while i < n:
        if pattern[j] == text_to_search[i]:
            i += 1
            j += 1

        if j == m:
            start = i - j
            # Check for word boundaries at the start and end of the match
            if is_word_boundary(text_to_search, start) and is_word_boundary(text_to_search, start + m):
                index = start  # First occurrence index in the entire text
                return True, [index]  # Return True and the index in a list

            j = lps[j - 1]

        elif i < n and pattern[j] != text_to_search[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return False, []  # Return False and an empty list if no match is found
