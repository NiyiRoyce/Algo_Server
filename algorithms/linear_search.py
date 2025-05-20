def search_linear(text: str, search_string: str) -> bool:
    """
    Performs a case-insensitive linear search for a whole word within the given text.

    The search string will only match if it is surrounded by spaces, line breaks,
    punctuation, or at the start/end of the string.
    
    Args:
        text (str): The text to search within
        search_string (str): The string to search for
        
    Returns:
        bool: True if the search string is found as a whole word, False otherwise
    """
    if not search_string:
        return False

    # Convert both the text and search string to lowercase for case-insensitive comparison
    text = text.lower()
    search_string = search_string.lower()
    n = len(text)
    m = len(search_string)
    
    # Check if search string is longer than the text
    if m > n:
        return False

    # Check word boundaries (space, tab, newline, punctuation)
    word_boundary_chars = {' ', '\t', '\n', ',', '.', ':', ';', '!', '?', '-'}

    for i in range(n - m + 1):
        # Check if the substring matches the search string
        if text[i:i+m] == search_string:
            # Check if it's the start of the string or the previous character is a word boundary
            before_ok = (i == 0) or (text[i-1] in word_boundary_chars)
            # Check if it's the end of the string or the next character is a word boundary
            after_ok = (i + m == n) or (text[i+m] in word_boundary_chars)
            
            # If both before and after conditions are satisfied, it's a whole word match
            if before_ok and after_ok:
                return True

    # If we get here, the search string was not found
    return False