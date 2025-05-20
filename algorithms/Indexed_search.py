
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

def indexed_search(
    text: str,
    search_string: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, List[Tuple[int, int]]]:
    """
    Searches for a string using a word-position index with improved word boundary handling.
    
    This implementation builds a word index for the text and performs lookups,
    properly handling case sensitivity and whole-word searches without regex.
    
    Parameters:
        text (str): The full input text.
        search_string (str): The string to search for.
        case_sensitive (bool): Whether the match should be case-sensitive.
        whole_word (bool): Whether to match only whole words.
        
    Returns:
        Tuple[bool, List[Tuple[int, int]]]: 
            - True if any match is found
            - List of (line_number, character_position) where the string appears
    """
    if not search_string or not text:
        return False, []

    # Normalize search string and text based on case sensitivity
    if not case_sensitive:
        normalized_search = search_string.lower()
        # Don't normalize the text yet - we'll do it line by line
    else:
        normalized_search = search_string

    # Build an optimized word position index
    # We'll index both whole words and substrings as needed
    positions = []
    
    for line_num, line in enumerate(text.splitlines()):
        # Apply case normalization if needed
        if not case_sensitive:
            normalized_line = line.lower()
        else:
            normalized_line = line
            
        # For whole word search
        if whole_word:
            # Track word positions
            last_pos = 0
            char_pos = 0
            
            # Split into words while keeping track of their positions
            while char_pos < len(normalized_line):
                # Skip non-word characters
                while char_pos < len(normalized_line) and not normalized_line[char_pos].isalnum():
                    char_pos += 1
                
                if char_pos >= len(normalized_line):
                    break
                
                # Found start of a word
                word_start = char_pos
                
                # Find the end of the word
                while char_pos < len(normalized_line) and normalized_line[char_pos].isalnum():
                    char_pos += 1
                
                # Extract the word
                word = normalized_line[word_start:char_pos]
                
                # Compare with normalized search string
                if word == normalized_search:
                    # We found a match - store line number and character position
                    positions.append((line_num, word_start))
        
        # For substring search (non-whole word)
        else:
            # Use efficient string search
            start_pos = 0
            while True:
                # Find the next occurrence
                pos = normalized_line.find(normalized_search, start_pos)
                if pos == -1:
                    break
                    
                # Found an occurrence
                positions.append((line_num, pos))
                
                # Move past this occurrence
                start_pos = pos + 1

    return bool(positions), positions