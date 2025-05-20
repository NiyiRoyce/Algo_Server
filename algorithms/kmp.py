from typing import List, Tuple

def is_word_boundary(text: str, pos: int) -> bool:
    """
    Check if a position in the text is at a word boundary.
    
    A word boundary is defined as:
    - The position is at the start of the text and the character is a word character
    - The position is at the end of the text and the preceding character is a word character
    - The position is in the middle of the text, with a word character on one side
      and a non-word character on the other side
    
    Parameters:
        text (str): The text to check
        pos (int): The position to check for a word boundary
        
    Returns:
        bool: True if the position is at a word boundary, False otherwise
    """
    # Length of the text
    n = len(text)
    
    # Check for out of bounds
    if pos < 0 or pos > n:
        return False
    
    # Check start of text
    if pos == 0:
        return pos < n and text[pos].isalnum()
    
    # Check end of text
    if pos == n:
        return text[pos-1].isalnum()
    
    # Check middle of text: word boundary exists if one side is a word char
    # and the other is not
    return (text[pos-1].isalnum() and not text[pos].isalnum()) or \
           (not text[pos-1].isalnum() and text[pos].isalnum())

def kmp_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, List[int]]:
    """
    Perform the Knuth-Morris-Pratt (KMP) string matching algorithm to search for 
    occurrences of the 'search_string' in 'text'. This implementation properly handles
    whole-word matching without relying on regex.

    Parameters:
        text (str): The text in which to search for the 'search_string'.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, search is case-sensitive; defaults to False.
        whole_word (bool): If True, search for whole words only; defaults to True.

    Returns:
        Tuple[bool, List[int]]: A tuple containing a boolean indicating if any match was found,
                                and a list of starting indices of all matches.
    """
    # Handle empty search string
    if not search_string:
        return False, []
    
    # Handle empty text
    if not text:
        return False, []
    
    # Normalize case if case sensitivity is off
    if not case_sensitive:
        text_to_search = text.lower()
        pattern = search_string.lower()
    else:
        text_to_search = text
        pattern = search_string
    
    def compute_lps_array(pattern: str) -> List[int]:
        """
        Compute the Longest Proper Prefix which is also a Suffix array for KMP algorithm.
        This is used to avoid unnecessary comparisons when a mismatch occurs.
        
        Parameters:
            pattern (str): The pattern for which to compute the LPS array
            
        Returns:
            List[int]: The LPS array
        """
        m = len(pattern)
        lps = [0] * m  # Initialize LPS array with zeros
        
        # Length of the previous longest prefix suffix
        length = 0
        i = 1
        
        # Calculate lps[i] for i = 1 to m-1
        while i < m:
            if pattern[i] == pattern[length]:
                # Found matching character, increment length and store it
                length += 1
                lps[i] = length
                i += 1
            else:
                # No match found
                if length != 0:
                    # Use the previously computed LPS value
                    length = lps[length - 1]
                else:
                    # No previous match, set LPS to 0 and move on
                    lps[i] = 0
                    i += 1
        
        return lps
    
    # Compute the LPS array for the pattern
    lps = compute_lps_array(pattern)
    matches = []
    
    # KMP search
    i = 0  # Index for text
    j = 0  # Index for pattern
    n = len(text_to_search)
    m = len(pattern)
    
    while i < n:
        # Current characters match
        if pattern[j] == text_to_search[i]:
            i += 1
            j += 1
        
        # Found a complete match
        if j == m:
            # Calculate the actual starting position
            start_pos = i - j
            
            # Check for whole word if required
            if not whole_word or (
                is_word_boundary(text_to_search, start_pos) and 
                is_word_boundary(text_to_search, start_pos + m)
            ):
                matches.append(start_pos)
            
            # Look for the next match, using the LPS array to avoid redundant comparisons
            j = lps[j - 1]
        
        # Mismatch after j matches
        elif i < n and pattern[j] != text_to_search[i]:
            if j != 0:
                # Use the LPS array to shift the pattern
                j = lps[j - 1]
            else:
                # No match at the first character, move to the next character in text
                i += 1
    
    return bool(matches), matches
