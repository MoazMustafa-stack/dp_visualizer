"""
0/1 Knapsack Problem Solver for DP Visualizer.

Implements the classic 0/1 Knapsack problem using dynamic programming.
Given a set of items with weights and values, determines the maximum value
that can be obtained without exceeding the weight capacity.

Recurrence Relation:
    dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt[i]] + val[i])

Where:
    - dp[i][w] = maximum value using first i items with capacity w
    - wt[i] = weight of item i
    - val[i] = value of item i

Author: DP Visualizer Project
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.tracer import create_tracer


def parse_items(items_string):
    """
    Parse items from command-line string format.

    Format: "A,2,6 B,3,10 C,4,12"
    Where each item is: name,weight,value

    Args:
        items_string (str): String containing item definitions.

    Returns:
        list: List of (name, weight, value) tuples.

    Raises:
        ValueError: If the format is invalid.
    """
    if not items_string or not items_string.strip():
        raise ValueError("Items string cannot be empty. Format: 'A,2,6 B,3,10'")

    items = []
    item_defs = items_string.strip().split()

    for idx, item_def in enumerate(item_defs):
        parts = item_def.split(',')
        if len(parts) != 3:
            raise ValueError(
                f"Invalid item format: '{item_def}'. Expected: name,weight,value"
            )

        name = parts[0].strip()
        try:
            weight = int(parts[1].strip())
            value = int(parts[2].strip())
        except ValueError:
            raise ValueError(
                f"Weight and value must be integers: '{item_def}'"
            )

        if weight < 0 or value < 0:
            raise ValueError(
                f"Weight and value must be non-negative: '{item_def}'"
            )

        items.append((name, weight, value))

    if not items:
        raise ValueError("No valid items found.")

    return items


def solve(items, capacity, tracer=None):
    """
    Solve the 0/1 Knapsack problem using dynamic programming.

    Builds the full DP table and performs traceback to find selected items.

    Args:
        items (list): List of (name, weight, value) tuples.
        capacity (int): Maximum weight capacity of the knapsack.
        tracer (DPTracer, optional): Tracer to record computation states.

    Returns:
        tuple: (dp_table, traceback_path, result_summary)
            - dp_table: 2D list of DP values
            - traceback_path: List of (row, col) in traceback order
            - result_summary: Dict with solution details
    """
    n = len(items)
    W = capacity

    # Handle edge cases
    if n == 0 or W <= 0:
        empty_table = [[0 for _ in range(W + 1)] for _ in range(n + 1)]
        return empty_table, [], {
            'max_value': 0,
            'total_weight': 0,
            'selected_items': [],
            'capacity': W,
            'num_items': n
        }

    # Initialize DP table with zeros
    # dp[i][w] = max value using first i items with capacity w
    dp = [[0 for _ in range(W + 1)] for _ in range(n + 1)]

    # Start recording if tracer provided
    if tracer:
        tracer.start_recording()
        # Record initial empty state
        tracer.record_state(
            table=[row[:] for row in dp],
            current_cell=None,
            dependencies=[],
            description="Initialize table with zeros",
            recurrence="dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt[i]] + val[i])",
            filled_cells=set()
        )

    # Track filled cells for visualization
    filled_cells = set()

    # -----------------------------------------------------------------------
    # Fill the DP table using bottom-up approach
    # -----------------------------------------------------------------------
    for i in range(1, n + 1):
        item_name, item_weight, item_value = items[i - 1]

        for w in range(W + 1):
            # Current cell being computed
            current = (i, w)

            # Option 1: Don't take item i
            # Value remains the same as without this item
            dont_take = dp[i - 1][w]

            # Option 2: Take item i (if it fits)
            take = 0
            dependencies = []

            if item_weight <= w:
                # Can take the item
                take = dp[i - 1][w - item_weight] + item_value
                # Dependencies: cell above and cell above-left
                dependencies = [(i - 1, w)]
                if w - item_weight >= 0:
                    dependencies.append((i - 1, w - item_weight))
            else:
                # Can't take - only dependency is cell above
                dependencies = [(i - 1, w)]

            # Apply recurrence relation
            if take > dont_take:
                dp[i][w] = take
            else:
                dp[i][w] = dont_take

            # Mark cell as filled
            filled_cells.add(current)

            # Record state if tracing
            if tracer:
                desc = f"Item {item_name} (wt={item_weight}, val={item_value}), cap={w}"
                if item_weight <= w:
                    recurrence_step = (
                        f"dp[{i}][{w}] = max(dp[{i-1}][{w}]={dont_take}, "
                        f"dp[{i-1}][{w-item_weight}]+{item_value}={take}) = {dp[i][w]}"
                    )
                else:
                    recurrence_step = (
                        f"dp[{i}][{w}] = dp[{i-1}][{w}] = {dp[i][w]} "
                        f"(item too heavy)"
                    )

                tracer.record_state(
                    table=[row[:] for row in dp],
                    current_cell=current,
                    dependencies=dependencies,
                    description=desc,
                    recurrence=recurrence_step,
                    filled_cells=filled_cells.copy()
                )

    # -----------------------------------------------------------------------
    # Traceback to find selected items
    # -----------------------------------------------------------------------
    traceback_path = []
    selected_items = []
    total_weight = 0

    # Start from the optimal cell (bottom-right)
    i, w = n, W
    optimal_cell = (i, w)

    # Add optimal cell to traceback
    traceback_path.append((i, w))

    while i > 0 and w > 0:
        item_name, item_weight, item_value = items[i - 1]

        # Check if item i was included
        if dp[i][w] != dp[i - 1][w]:
            # Item was included
            selected_items.append(items[i - 1])
            total_weight += item_weight

            # Move to the state before taking this item
            w -= item_weight
            i -= 1
        else:
            # Item was not included, move up
            i -= 1

        if i >= 0 and w >= 0:
            traceback_path.append((i, w))

    # Reverse to get items in original order
    selected_items.reverse()

    # Calculate complexity info
    cells_computed = n * (W + 1)
    traceback_steps = len(traceback_path)

    # Prepare result summary
    result_summary = {
        'max_value': dp[n][W],
        'total_weight': total_weight,
        'selected_items': [item[0] for item in selected_items],
        'item_details': selected_items,
        'capacity': W,
        'num_items': n,
        'time_complexity': f'O({n} x {W})',
        'space_complexity': f'O({n} x {W})',
        'cells_computed': cells_computed,
        'traceback_steps': traceback_steps
    }

    if tracer:
        tracer.stop_recording()

    return dp, traceback_path, result_summary


def get_row_headers(items):
    """
    Generate row headers for the DP table.

    Row 0 is empty (no items), row i corresponds to item i-1.

    Args:
        items (list): List of (name, weight, value) tuples.

    Returns:
        list: Row header strings.
    """
    headers = ["0"]  # Row 0: no items
    for i, (name, weight, value) in enumerate(items, 1):
        headers.append(f"{name}")
    return headers


def get_col_headers(capacity):
    """
    Generate column headers for the DP table.

    Column w represents capacity w.

    Args:
        capacity (int): Maximum weight capacity.

    Returns:
        list: Column header strings.
    """
    return [str(w) for w in range(capacity + 1)]


# ---------------------------------------------------------------------------
# Self-test when run directly
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    # Test with classic example
    test_items = [("A", 2, 6), ("B", 3, 10), ("C", 4, 12)]
    capacity = 5

    print("Testing 0/1 Knapsack Solver")
    print(f"Items: {test_items}")
    print(f"Capacity: {capacity}")
    print()

    dp, path, result = solve(test_items, capacity)

    print(f"Max Value: {result['max_value']}")
    print(f"Total Weight: {result['total_weight']}")
    print(f"Selected Items: {result['selected_items']}")
    print(f"Traceback Path: {path}")
