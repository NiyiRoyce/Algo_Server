import re
from typing import List, Tuple

def search_linear(
    search_string: str,
    file_path: str,
    case_sensitive: bool = False,
    whole_word: bool = True
) -> Tuple[bool, List[int]]:
    """
    Performs a linear search for a string in a file.
    
    Parameters:
        search_string (str): The string to search for.
        file_path (str): Path to the file to search in.
        case_sensitive (bool): Whether to consider case when searching.
        whole_word (bool): Whether to match only whole words.
        
    Returns:
        Tuple[bool, List[int]]: A tuple containing:
            - bool: True if the string was found, False otherwise.
            - List[int]: List of positions where the string was found.
    """
    if not search_string:
        return (False, [])
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        
        flags = 0 if case_sensitive else re.IGNORECASE

        if whole_word:
            pattern = r'\b' + re.escape(search_string) + r'\b'
            matches = [m.start() for m in re.finditer(pattern, text, flags)]
        else:
            if not case_sensitive:
                text_lower = text.lower()
                search_string_lower = search_string.lower()
                matches = [i for i in range(len(text_lower) - len(search_string) + 1)
                           if text_lower[i:i + len(search_string)] == search_string_lower]
            else:
                matches = [i for i in range(len(text) - len(search_string) + 1)
                           if text[i:i + len(search_string)] == search_string]

        return (True, matches) if matches else (False, [])
    
    except Exception as e:
        print(f"Error in linear search: {str(e)}")
        return (False, [])