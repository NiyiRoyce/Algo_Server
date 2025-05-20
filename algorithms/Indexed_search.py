def indexed_search(text: str, search_string: str) -> bool:
    """
    Performs a case-insensitive search for whole-word matches of 'search_string'
    across multiple lines of text.

    Parameters:
        text (str): The full input text.
        search_string (str): The string to search for.

    Returns:
        bool: True if the search string is found as a whole word in the text, False otherwise.
    """
    if not search_string or not text:
        return False

    normalized_search = search_string.lower()

    for line in text.splitlines():
        normalized_line = line.lower()
        start = 0

        while start <= len(normalized_line) - len(normalized_search):
            pos = normalized_line.find(normalized_search, start)
            if pos == -1:
                break

            # Check word boundaries
            before = pos == 0 or not normalized_line[pos - 1].isalnum()
            after = pos + len(normalized_search) == len(normalized_line) or not normalized_line[pos + len(normalized_search)].isalnum()

            if before and after:
                return True

            start = pos + 1

    return False
