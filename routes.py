# Importing necessary search algorithms from the 'algorithms' module
from algorithms.binary_search import binary_search
from algorithms.hash_table import hash_table_search
from algorithms.kmp import kmp_search
from algorithms.linear_search import search_linear
from algorithms.rabin_karp import rabin_karp



# Available routes and their corresponding handlers
ROUTES = {
    "binary_search": binary_search,            # Handles binary search algorithm
    "hash_table_search": hash_table_search,    # Handles hash table search
    "kmp_search": kmp_search,                  # Handles Knuth-Morris-Pratt search
    "linear_search":search_linear,            # Handles linear search algorithm
    "rabin_karp": rabin_karp,                  # Handles Rabin-Karp search
}
