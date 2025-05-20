def indexed_search(text: str, search_string: str) -> tuple:
    """
    Performs a case-insensitive search for whole-word matches of 'search_string'
    across multiple lines of text.

    Parameters:
        text (str): The full input text.
        search_string (str): The string to search for.

    Returns:
        tuple: (bool, index) where:
               - bool is True if the search string is found, False otherwise.
               - index is the index of the first occurrence as a list [i] if found, or an empty list [] if not found.
    """
    if not search_string or not text:
        return False, []  # Return False and empty list if search string or text is empty

    normalized_search = search_string.lower()

    for line_num, line in enumerate(text.splitlines(), start=1):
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
                index = sum(len(line) + 1 for line in text.splitlines()[:line_num - 1]) + pos  # Calculate global index
                return True, [index]  # Return True and the index of the first occurrence as a list

            start = pos + 1

    return False, []  # Return False and empty list if no match is found
