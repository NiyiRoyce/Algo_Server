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

def rabin_karp(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, List[int]]:
    """
    Perform a Rabin-Karp search for 'search_string' in the 'text', with proper handling
    of whole-word matching without relying on regex.

    Parameters:
        text (str): The text to search within.
        search_string (str): The string to search for.
        case_sensitive (bool): If True, the search will be case-sensitive. Defaults to False.
        whole_word (bool): If True, the search will only match whole words. Defaults to True.

    Returns:
        Tuple[bool, List[int]]: A tuple where the first element is a boolean indicating 
                                whether the search string was found, and the second element 
                                is a list of positions (indices) where the search string 
                                occurs in the text.
    """
    # Handle empty search string
    if not search_string:
        return False, []
    
    # Handle empty text or search string longer than text
    if not text or len(search_string) > len(text):
        return False, []
    
    # Normalize case if case sensitivity is off
    if not case_sensitive:
        text_to_search = text.lower()
        pattern = search_string.lower()
    else:
        text_to_search = text
        pattern = search_string
    
    # Parameters for the hash function
    d = 256  # Number of characters in the input alphabet
    q = 101989  # A large prime number
    
    matches = []
    n = len(text_to_search)
    m = len(pattern)
    
    # Calculate the hash value for pattern and first window of text
    pattern_hash = 0
    text_hash = 0
    
    # The value of h would be pow(d, m-1) % q
    # This is needed for removing the leading digit later
    h = 1
    for i in range(m-1):
        h = (h * d) % q
    
    # Calculate the hash value of pattern and first window of text
    for i in range(m):
        pattern_hash = (d * pattern_hash + ord(pattern[i])) % q
        text_hash = (d * text_hash + ord(text_to_search[i])) % q
    
    # Slide the pattern over text one by one
    for i in range(n - m + 1):
        # Check if the hash values match
        if pattern_hash == text_hash:
            # Verify character by character to handle hash collisions
            match = True
            for j in range(m):
                if text_to_search[i+j] != pattern[j]:
                    match = False
                    break
            
            if match:
                # Check for whole word if required
                if not whole_word or (
                    is_word_boundary(text_to_search, i) and 
                    is_word_boundary(text_to_search, i + m)
                ):
                    matches.append(i)
        
        # Calculate hash value for next window using rolling hash:
        # Remove leading digit, add trailing digit
        if i < n - m:
            text_hash = (d * (text_hash - ord(text_to_search[i]) * h) + ord(text_to_search[i + m])) % q
            
            # We might get negative value of text_hash, converting it to positive
            if text_hash < 0:
                text_hash += q
    
    return bool(matches), matches