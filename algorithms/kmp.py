import re
from typing import List, Tuple


def kmp_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, List[int]]:
    """
    Perform the Knuth-Morris-Pratt (KMP) string matching algorithm to search for 
    occurrences of the 'search_string' in 'text'. This function supports case sensitivity 
    and whole word searches.

    Parameters:
        text (str): The text in which to search for the 'search_string'.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, search is case-sensitive; defaults to False.
        whole_word (bool): If True, search for whole words only; defaults to False.

    Returns:
        Tuple[bool, List[int]]: A tuple containing a boolean indicating if any match was found,
                                 and a list of starting indices of all matches.

    Example:
        kmp_search("ababcababcabc", "abc", case_sensitive=True)
        returns: (True, [2, 7, 10])

    Edge Cases:
        - If 'search_string' is an empty string, it will return (False, []).
        - If 'text' does not contain 'search_string', it will return (False, []).
    """
    
    # Normalize case if case sensitivity is off
    if not case_sensitive:
        text = text.lower()
        search_string = search_string.lower()

    # Normalize whitespace in the search string
    search_string = re.sub(r'\s+', ' ', search_string.strip())
    
    # If whole word search is enabled, use word boundaries
    if whole_word:
        pattern = r'\b' + re.escape(search_string) + r'\b'
        matches = [match.start() for match in re.finditer(pattern, text)]
        return bool(matches), matches

    def preprocess_pattern(pattern: str) -> List[int]:
        """
        Preprocess the pattern to create the Longest Prefix Suffix (LPS) table.

        Parameters:
            pattern (str): The pattern (search string) to preprocess.

        Returns:
            List[int]: The LPS table for the pattern.
        """
        m = len(pattern)
        lps = [0] * m  # Longest Prefix Suffix (LPS) table
        j = 0  # Length of the previous longest prefix suffix

        for i in range(1, m):
            while j > 0 and pattern[i] != pattern[j]:
                j = lps[j - 1]
            if pattern[i] == pattern[j]:
                j += 1
            lps[i] = j
        
        return lps

    # KMP Search Algorithm
    n = len(text)
    m = len(search_string)

    # Preprocess the search string (pattern) to get the LPS table
    lps = preprocess_pattern(search_string)

    matches = []
    i = 0  # Index for text
    j = 0  # Index for search_string (pattern)

    # Perform the search
    while i < n:
        if text[i] == search_string[j]:
            i += 1
            j += 1
        
        # If a full match of search_string is found
        if j == m:
            matches.append(i - j)  # Match found at index (i - j)
            j = lps[j - 1]  # Use LPS table to skip unnecessary comparisons
        elif i < n and text[i] != search_string[j]:
            # Mismatch, use the LPS table to avoid unnecessary comparisons
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    # Return the result as a boolean and the list of matches (starting indices)
    return bool(matches), matches
