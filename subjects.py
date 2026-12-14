"""Rank 04 Python exam subjects extracted from rank04.42exam.net."""

from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass(frozen=True)
class Subject:
    id: int
    level: int
    difficulty: str
    name: str
    file: str
    signature: str
    description: str
    examples: List[Dict[str, str]]


SUBJECTS: List[Subject] = [
    Subject(
        id=1,
        level=1,
        difficulty="easy",
        name="py_array_rotation_detector",
        file="py_array_rotation_detector.py",
        signature="def array_rotation_detector(arr1: list, arr2: list) -> bool:",
        description=(
            "Write a Python function that takes two lists (arrays) as parameters and\n"
            "determines if the second list is a rotation of the first list (left or right).\n\n"
            "A rotation means that the elements are shifted circularly. For example,\n"
            "shifting [1, 2, 3] to the right by one position results in [3, 1, 2].\n\n"
            "The function must return True if arr2 is a rotation of arr1, and False otherwise.\n"
            "If the arrays have different lengths, they cannot be rotations of each other.\n"
            "Two empty arrays are considered rotations of each other."
        ),
        examples=[
            {"input": "array_rotation_detector([1, 2, 3, 4, 5], [4, 5, 1, 2, 3])", "output": "True"},
            {"input": "array_rotation_detector([1, 2, 3, 4, 5], [5, 1, 2, 3, 4])", "output": "True"},
            {"input": "array_rotation_detector([1, 2, 3], [3, 2, 1])", "output": "False"},
            {"input": "array_rotation_detector([1, 2], [1, 2, 3])", "output": "False"},
            {"input": "array_rotation_detector([], [])", "output": "True"},
        ],
    ),
    Subject(
        id=2,
        level=1,
        difficulty="medium",
        name="py_constellation_mapper",
        file="py_constellation_mapper.py",
        signature="def constellation_mapper(stars: list[tuple[int, int]], dim: int) -> list[str]:",
        description=(
            "Write a function that maps a constellation of stars onto a grid and returns\n"
            "the visual representation as a list of strings.\n\n"
            "The function should:\n"
            "- Take a list of star coordinates as tuples (row, col) and grid size as integer\n"
            "- Return a list of strings representing the grid\n"
            "- Stars are represented by '*' and empty spaces by '.'\n"
            "- Grid coordinates start from (0, 0) at top-left\n"
            "- Ignore coordinates outside the grid boundaries\n"
            "- Handle duplicate coordinates (star appears only once)"
        ),
        examples=[
            {"input": "constellation_mapper([(0, 0), (1, 1), (2, 2)], 3)", "output": "['*..', '.*.', '..*']"},
            {"input": "constellation_mapper([(1, 1), (0, 1), (2, 1), (1, 0), (1, 2)], 3)", "output": "['.*.', '***', '.*.']"},
            {"input": "constellation_mapper([], 2)", "output": "['..', '..']"},
            {"input": "constellation_mapper([(0, 0), (0, 0), (1, 1)], 2)", "output": "['*.', '.*']"},
            {"input": "constellation_mapper([(0, 0), (5, 5)], 3)", "output": "['*..', '...', '...']"},
            {"input": "constellation_mapper([(1, 0), (1, 1), (1, 2)], 3)", "output": "['...', '***', '...']"},
        ],
    ),
    Subject(
        id=3,
        level=2,
        difficulty="easy",
        name="py_list_intersection_finder",
        file="py_list_intersection_finder.py",
        signature="def list_intersection_finder(lists: list[list[int]]) -> list[int]:",
        description=(
            "Write a function that finds the intersection of multiple sorted lists.\n"
            "Return a new list containing elements that appear in ALL input lists, in sorted order.\n\n"
            "The function should:\n"
            "- Return elements that appear in ALL lists\n"
            "- Result should be sorted in ascending order\n"
            "- Remove duplicates from the result\n"
            "- Handle empty input or empty lists gracefully\n"
            "- If any list is empty, the intersection is empty"
        ),
        examples=[
            {"input": "list_intersection_finder([[1, 2, 3], [2, 3, 4], [2, 3, 5]])", "output": "[2, 3]"},
            {"input": "list_intersection_finder([[1, 2, 3, 4], [2, 4, 6, 8], [4, 8, 12]])", "output": "[4]"},
            {"input": "list_intersection_finder([[1, 1, 2, 3], [1, 2, 2, 3], [1, 2, 3, 3]])", "output": "[1, 2, 3]"},
            {"input": "list_intersection_finder([[1, 2, 3], [4, 5, 6]])", "output": "[]"},
            {"input": "list_intersection_finder([])", "output": "[]"},
            {"input": "list_intersection_finder([[1, 2, 3], []])", "output": "[]"},
            {"input": "list_intersection_finder([[5]])", "output": "[5]"},
        ],
    ),
    Subject(
        id=4,
        level=2,
        difficulty="medium",
        name="py_merge_sorted_lists",
        file="py_merge_sorted_lists.py",
        signature="def merge_sorted_lists(lists: list[list[int]]) -> list[int]:",
        description=(
            "Write a function that merges multiple sorted lists into one sorted list\n"
            "while maintaining the sort order efficiently.\n\n"
            "The function should:\n"
            "- Take a list of sorted integer lists as input\n"
            "- Return a single merged list in ascending order\n"
            "- Preserve all duplicate elements in the final result\n"
            "- Handle empty lists and empty input gracefully\n"
            "- Maintain optimal efficiency for large inputs\n\n"
            "Rules:\n"
            "- All input lists are guaranteed to be sorted in ascending order\n"
            "- Empty lists should be ignored during merging\n"
            "- Return empty list if no valid input is provided\n"
            "- Preserve duplicates across different lists\n"
            "- Handle negative numbers correctly\n\n"
            "Edge cases to handle:\n"
            "- Empty input list: return empty list\n"
            "- Lists containing only empty lists: return empty list\n"
            "- Single list input: return copy of that list\n"
            "- All duplicate elements: preserve all instances\n"
            "- Negative numbers: handle correctly in sort order"
        ),
        examples=[
            {"input": "merge_sorted_lists([[1, 3, 5], [2, 4, 6]])", "output": "[1, 2, 3, 4, 5, 6]"},
            {"input": "merge_sorted_lists([[1, 5, 9], [2, 3, 8], [4, 6, 7]])", "output": "[1, 2, 3, 4, 5, 6, 7, 8, 9]"},
            {"input": "merge_sorted_lists([[5], [1, 3], [2, 4]])", "output": "[1, 2, 3, 4, 5]"},
            {"input": "merge_sorted_lists([[1, 1, 2], [2, 3, 3]])", "output": "[1, 1, 2, 2, 3, 3]"},
            {"input": "merge_sorted_lists([[], [1, 2, 3]])", "output": "[1, 2, 3]"},
            {"input": "merge_sorted_lists([[-5, -1, 0], [-3, 2, 4]])", "output": "[-5, -3, -1, 0, 2, 4]"},
            {"input": "merge_sorted_lists([[10], [10], [10]])", "output": "[10, 10, 10]"},
        ],
    ),
    Subject(
        id=5,
        level=3,
        difficulty="hard",
        name="py_palindrome_partitioner",
        file="py_palindrome_partitioner.py",
        signature="def palindrome_partitioner(s: str) -> int:",
        description=(
            "Given a string `s`, find the minimum number of cuts needed to partition it\n"
            "such that every resulting substring is a palindrome.\n\n"
            "A cut divides the string between two characters. With `c` cuts, the string\n"
            "is split into `c + 1` substrings. We want the minimum number of cuts `c`\n"
            "such that all parts are palindromes.\n\n"
            "Return this minimum number of cuts (an integer).\n\n"
            "Constraints:\n"
            "- An empty string or a string of length 1 is already a palindrome -> 0 cuts.\n"
            "- If the entire string is already a palindrome -> 0 cuts.\n"
            "- In the worst case (all characters are distinct), the result is len(s) - 1 cuts."
        ),
        examples=[
            {"input": 'palindrome_partitioner("aab")', "output": "1"},
            {"input": 'palindrome_partitioner("aba")', "output": "0"},
            {"input": 'palindrome_partitioner("abc")', "output": "2"},
        ],
    ),
    Subject(
        id=6,
        level=3,
        difficulty="hard",
        name="py_package_dependency_resolver",
        file="py_package_dependency_resolver.py",
        signature="def package_dependency_resolver(packages: dict[str, list[str]]) -> list[str]:",
        description=(
            "Write a function that determines a valid package installation order by\n"
            "resolving dependencies. Use topological sorting to ensure dependencies are\n"
            "installed before the packages that require them.\n\n"
            "The function should:\n"
            "- Take a dictionary where keys are package names and values are lists of dependencies\n"
            "- Return packages in installation order (dependencies first)\n"
            "- Return empty list if no valid order exists (circular dependencies)\n"
            "- Handle empty input and isolated dependency chains\n"
            "- Ignore references to packages not in the input dictionary\n\n"
            "Algorithm requirements:\n"
            "- Use topological sorting (e.g., Kahn's algorithm)\n"
            "- Process packages with no remaining dependencies first\n"
            "- Ensure deterministic output when multiple valid orders exist\n\n"
            "Edge cases to handle:\n"
            "- Empty input: return empty list\n"
            "- Packages with no dependencies: include in output first\n"
            "- Multiple independent chains: process all chains\n"
            "- Circular dependencies: return empty list\n"
            "- Non-existent dependencies: ignore missing packages\n"
            "- Self-dependencies: return empty list\n\n"
            "Notes:\n"
            "- For deterministic output, process packages alphabetically when choices exist\n"
            "- A package cannot be installed until all its dependencies are installed\n"
            "- If any circular dependency exists, no valid installation order is possible"
        ),
        examples=[
            {
                "input": 'package_dependency_resolver({"app": ["database"], "database": ["driver"], "driver": []})',
                "output": '["driver", "database", "app"]',
            },
            {
                "input": 'package_dependency_resolver({"A": [], "B": ["A"], "C": ["A", "B"]})',
                "output": '["A", "B", "C"]',
            },
            {"input": "package_dependency_resolver({})", "output": "[]"},
            {"input": 'package_dependency_resolver({"X": ["Y"], "Y": ["X"]})', "output": "[]"},
            {
                "input": 'package_dependency_resolver({"web": [], "api": [], "frontend": ["web"], "backend": ["api"]})',
                "output": '["api", "web", "backend", "frontend"]',
            },
        ],
    ),
    Subject(
        id=7,
        level=4,
        difficulty="hard",
        name="py_sliding_window_maximum",
        file="py_sliding_window_maximum.py",
        signature="def sliding_window_maximum(nums: list[int], k: int) -> list[int]:",
        description=(
            "Write a function that finds the maximum element in each sliding window of\n"
            "size k in an array. Return a list of maximums for each window position.\n\n"
            "The function should:\n"
            "- Slide a window of size k through the array\n"
            "- Find the maximum element in each window position\n"
            "- Return a list of maximum values\n"
            "- Handle edge cases (empty array, k <= 0, k > array length)\n"
            "- Return empty list for invalid inputs"
        ),
        examples=[
            {"input": "sliding_window_maximum([1, 3, -1, -3, 5, 3, 6, 7], 3)", "output": "[3, 3, 5, 5, 6, 7]"},
            {"input": "sliding_window_maximum([1, 2, 3, 4, 5], 2)", "output": "[2, 3, 4, 5]"},
            {"input": "sliding_window_maximum([5, 4, 3, 2, 1], 1)", "output": "[5, 4, 3, 2, 1]"},
            {"input": "sliding_window_maximum([1, 2, 3], 3)", "output": "[3]"},
            {"input": "sliding_window_maximum([1, 2, 3], 4)", "output": "[]"},
            {"input": "sliding_window_maximum([], 2)", "output": "[]"},
            {"input": "sliding_window_maximum([1, 2, 3], 0)", "output": "[]"},
        ],
    ),
]


def subjects_by_level() -> Dict[int, List[Subject]]:
    grouped: Dict[int, List[Subject]] = {1: [], 2: [], 3: [], 4: []}
    for s in SUBJECTS:
        grouped[s.level].append(s)
    return grouped


def get_subject_by_name(name: str) -> Subject:
    for s in SUBJECTS:
        if s.name == name:
            return s
    raise KeyError(f"Unknown subject: {name}")
