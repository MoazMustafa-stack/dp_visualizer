"""
Longest Common Subsequence (LCS) Solver for DP Visualizer.

Implements the classic LCS problem using dynamic programming.
Given two strings, finds the longest subsequence present in both.

Recurrence Relation:
    if X[i-1] == Y[j-1]:
        dp[i][j] = dp[i-1][j-1] + 1
    else:
        dp[i][j] = max(dp[i-1][j], dp[i][j-1])

Where:
    - dp[i][j] = length of LCS of X[0..i-1] and Y[0..j-1]
    - X, Y are the input strings

Author: DP Visualizer Project
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.tracer import create_tracer


def solve(str1, str2, tracer=None):
    """
    Solve the Longest Common Subsequence problem using dynamic programming.

    Builds the full DP table and performs traceback to reconstruct the LCS.

    Args:
        str1 (str): First input string.
        str2 (str): Second input string.
        tracer (DPTracer, optional): Tracer to record computation states.

    Returns:
        tuple: (dp_table, traceback_path, result_summary)
            - dp_table: 2D list of LCS lengths
            - traceback_path: List of (row, col, direction) in traceback order
            - result_summary: Dict with solution details including LCS string
    """
    m = len(str1)
    n = len(str2)

    # Handle edge cases
    if m == 0 or n == 0:
        empty_table = [[0 for _ in range(n + 1)] for _ in range(m + 1)]
        return empty_table, [], {
            'lcs': '',
            'length': 0,
            'str1': str1,
            'str2': str2,
            'matched_chars': [],
            'time_complexity': f'O({m} x {n})',
            'space_complexity': f'O({m} x {n})',
            'cells_computed': 0,
            'traceback_steps': 0
        }

    # Initialize DP table
    # dp[i][j] = length of LCS of str1[0..i-1] and str2[0..j-1]
    dp = [[0 for _ in range(n + 1)] for _ in range(m + 1)]

    # Direction table for traceback (optional, can be derived from dp)
    # 'diag' = ↖ (match), 'up' = ↑, 'left' = ←
    directions = [[None for _ in range(n + 1)] for _ in range(m + 1)]

    # Start recording if tracer provided
    if tracer:
        tracer.start_recording()
        tracer.record_state(
            table=[row[:] for row in dp],
            current_cell=None,
            dependencies=[],
            description="Initialize table with zeros",
            recurrence=(
                "if X[i-1] == Y[j-1]: dp[i][j] = dp[i-1][j-1] + 1\n"
                "else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])"
            ),
            filled_cells=set()
        )

    filled_cells = set()

    # -----------------------------------------------------------------------
    # Fill the DP table
    # -----------------------------------------------------------------------
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            current = (i, j)

            if str1[i - 1] == str2[j - 1]:
                # Characters match - extend LCS
                dp[i][j] = dp[i - 1][j - 1] + 1
                directions[i][j] = 'diag'
                dependencies = [(i - 1, j - 1)]

                recurrence_step = (
                    f"dp[{i}][{j}]: '{str1[i-1]}'=='{str2[j-1]}' match, "
                    f"dp[{i-1}][{j-1}]+1 = {dp[i][j]}"
                )
            else:
                # Characters don't match - take max of top or left
                if dp[i - 1][j] >= dp[i][j - 1]:
                    dp[i][j] = dp[i - 1][j]
                    directions[i][j] = 'up'
                    dependencies = [(i - 1, j)]
                else:
                    dp[i][j] = dp[i][j - 1]
                    directions[i][j] = 'left'
                    dependencies = [(i, j - 1)]

                recurrence_step = (
                    f"dp[{i}][{j}]: '{str1[i-1]}'!='{str2[j-1]}', "
                    f"max({dp[i-1][j]}, {dp[i][j-1]}) = {dp[i][j]}"
                )

            filled_cells.add(current)

            if tracer:
                tracer.record_state(
                    table=[row[:] for row in dp],
                    current_cell=current,
                    dependencies=dependencies,
                    description=f"Comparing '{str1[i-1]}' with '{str2[j-1]}'",
                    recurrence=recurrence_step,
                    filled_cells=filled_cells.copy()
                )

    # -----------------------------------------------------------------------
    # Traceback to reconstruct LCS
    # -----------------------------------------------------------------------
    traceback_path = []
    lcs_chars = []
    matched_positions = []  # Track which positions matched

    i, j = m, n
    optimal_cell = (i, j)
    traceback_path.append((i, j, 'end'))

    while i > 0 and j > 0:
        if str1[i - 1] == str2[j - 1]:
            # Match found - part of LCS
            lcs_chars.append(str1[i - 1])
            matched_positions.append((i - 1, j - 1, str1[i - 1]))
            traceback_path.append((i - 1, j - 1, 'diag'))
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            traceback_path.append((i - 1, j, 'up'))
            i -= 1
        else:
            traceback_path.append((i, j - 1, 'left'))
            j -= 1

    # Reverse to get correct order
    lcs_chars.reverse()
    matched_positions.reverse()
    traceback_path.reverse()

    lcs = ''.join(lcs_chars)

    # Calculate complexity
    cells_computed = m * n
    traceback_steps = len(traceback_path)

    # Build direction arrows display for matched characters
    direction_arrows = []
    for pos in matched_positions:
        direction_arrows.append(f"  Position ({pos[0]},{pos[1]}): '{pos[2]}' - matched")

    result_summary = {
        'lcs': lcs,
        'length': len(lcs),
        'str1': str1,
        'str2': str2,
        'matched_chars': matched_positions,
        'direction_arrows': direction_arrows,
        'time_complexity': f'O({m} x {n})',
        'space_complexity': f'O({m} x {n})',
        'cells_computed': cells_computed,
        'traceback_steps': traceback_steps
    }

    if tracer:
        tracer.stop_recording()

    return dp, traceback_path, result_summary


def get_direction_arrow(direction):
    """
    Get the Unicode arrow symbol for traceback direction.

    Args:
        direction (str): Direction type ('diag', 'up', 'left', 'end').

    Returns:
        str: Unicode arrow character.
    """
    arrows = {
        'diag': '↖',
        'up': '↑',
        'left': '←',
        'end': '★'
    }
    return arrows.get(direction, '')


def get_row_headers(str1):
    """
    Generate row headers for the LCS table.

    Row 0 is empty, row i corresponds to str1[i-1].

    Args:
        str1 (str): First input string.

    Returns:
        list: Row header characters.
    """
    headers = ['0']  # Empty string row
    for char in str1:
        headers.append(char)
    return headers


def get_col_headers(str2):
    """
    Generate column headers for the LCS table.

    Column 0 is empty, column j corresponds to str2[j-1].

    Args:
        str2 (str): Second input string.

    Returns:
        list: Column header characters.
    """
    headers = ['0']  # Empty string column
    for char in str2:
        headers.append(char)
    return headers


# ---------------------------------------------------------------------------
# Self-test when run directly
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    # Test with classic LCS example
    str1 = "ABCBDAB"
    str2 = "BDCABA"

    print("Testing LCS Solver")
    print(f"String 1: {str1}")
    print(f"String 2: {str2}")
    print()

    dp, path, result = solve(str1, str2)

    print(f"LCS: '{result['lcs']}'")
    print(f"Length: {result['length']}")
    print(f"Matched positions: {result['matched_chars']}")
    print(f"Traceback path length: {len(path)}")
