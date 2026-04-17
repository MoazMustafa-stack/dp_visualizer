"""
Edit Distance (Levenshtein) Solver for DP Visualizer.

Implements the classic Edit Distance problem using dynamic programming.
Given two strings, finds the minimum number of operations (insert, delete,
replace) to transform one string into another.

Recurrence Relation:
    if source[i-1] == target[j-1]:
        dp[i][j] = dp[i-1][j-1]  (no operation needed)
    else:
        dp[i][j] = 1 + min(
            dp[i-1][j],      # DELETE
            dp[i][j-1],      # INSERT
            dp[i-1][j-1]     # REPLACE
        )

Where:
    - dp[i][j] = minimum edit distance between source[0..i-1] and target[0..j-1]

Author: DP Visualizer Project
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.tracer import create_tracer

# Operation labels for traceback
OP_INSERT = 'INSERT'
OP_DELETE = 'DELETE'
OP_REPLACE = 'REPLACE'
OP_MATCH = 'MATCH'


def solve(source, target, tracer=None):
    """
    Solve the Edit Distance problem using dynamic programming.

    Builds the full DP table and performs traceback to reconstruct the
    sequence of edit operations.

    Args:
        source (str): Source string to transform from.
        target (str): Target string to transform to.
        tracer (DPTracer, optional): Tracer to record computation states.

    Returns:
        tuple: (dp_table, traceback_path, result_summary)
            - dp_table: 2D list of edit distances
            - traceback_path: List of (row, col, operation) in traceback order
            - result_summary: Dict with solution details including edit script
    """
    m = len(source)
    n = len(target)

    # Initialize DP table
    # dp[i][j] = minimum edit distance between source[0..i-1] and target[0..j-1]
    dp = [[0 for _ in range(n + 1)] for _ in range(m + 1)]

    # Operation table to track which operation was used
    operations = [[None for _ in range(n + 1)] for _ in range(m + 1)]

    # Start recording if tracer provided
    if tracer:
        tracer.start_recording()
        tracer.record_state(
            table=[row[:] for row in dp],
            current_cell=None,
            dependencies=[],
            description="Initialize table",
            recurrence=(
                "if src[i-1] == tgt[j-1]: dp[i][j] = dp[i-1][j-1]\n"
                "else: dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])"
            ),
            filled_cells=set()
        )

    filled_cells = set()

    # -----------------------------------------------------------------------
    # Initialize base cases
    # -----------------------------------------------------------------------
    # Transforming empty source to target[0..j-1] requires j insertions
    for j in range(n + 1):
        dp[0][j] = j
        operations[0][j] = OP_INSERT if j > 0 else None
        filled_cells.add((0, j))

        if tracer and j > 0:
            tracer.record_state(
                table=[row[:] for row in dp],
                current_cell=(0, j),
                dependencies=[(0, j - 1)],
                description=f"Base case: empty source -> target[0:{j}]",
                recurrence=f"dp[0][{j}] = {j} (insert {j} chars)",
                filled_cells=filled_cells.copy()
            )

    # Transforming source[0..i-1] to empty target requires i deletions
    for i in range(1, m + 1):
        dp[i][0] = i
        operations[i][0] = OP_DELETE
        filled_cells.add((i, 0))

        if tracer:
            tracer.record_state(
                table=[row[:] for row in dp],
                current_cell=(i, 0),
                dependencies=[(i - 1, 0)],
                description=f"Base case: source[0:{i}] -> empty target",
                recurrence=f"dp[{i}][0] = {i} (delete {i} chars)",
                filled_cells=filled_cells.copy()
            )

    # -----------------------------------------------------------------------
    # Fill the DP table
    # -----------------------------------------------------------------------
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            current = (i, j)

            if source[i - 1] == target[j - 1]:
                # Characters match - no operation needed
                dp[i][j] = dp[i - 1][j - 1]
                operations[i][j] = OP_MATCH
                dependencies = [(i - 1, j - 1)]

                recurrence_step = (
                    f"dp[{i}][{j}]: '{source[i-1]}'=='{target[j-1]}' match, "
                    f"cost = {dp[i][j]} (no operation)"
                )
            else:
                # Characters differ - find minimum cost operation
                delete_cost = dp[i - 1][j] + 1      # DELETE from source
                insert_cost = dp[i][j - 1] + 1      # INSERT into source
                replace_cost = dp[i - 1][j - 1] + 1  # REPLACE in source

                # Find minimum
                min_cost = delete_cost
                best_op = OP_DELETE
                dependencies = [(i - 1, j)]

                if insert_cost < min_cost:
                    min_cost = insert_cost
                    best_op = OP_INSERT
                    dependencies = [(i, j - 1)]

                if replace_cost < min_cost:
                    min_cost = replace_cost
                    best_op = OP_REPLACE
                    dependencies = [(i - 1, j - 1)]

                dp[i][j] = min_cost
                operations[i][j] = best_op

                recurrence_step = (
                    f"dp[{i}][{j}]: '{source[i-1]}'!='{target[j-1]}', "
                    f"min(DEL={delete_cost}, INS={insert_cost}, REP={replace_cost}) = {dp[i][j]} "
                    f"({best_op})"
                )

            filled_cells.add(current)

            if tracer:
                tracer.record_state(
                    table=[row[:] for row in dp],
                    current_cell=current,
                    dependencies=dependencies,
                    description=f"Comparing '{source[i-1]}' with '{target[j-1]}'",
                    recurrence=recurrence_step,
                    filled_cells=filled_cells.copy()
                )

    # -----------------------------------------------------------------------
    # Traceback to reconstruct edit sequence
    # -----------------------------------------------------------------------
    traceback_path = []
    edit_script = []
    step_number = 1

    i, j = m, n
    optimal_cell = (i, j)
    traceback_path.append((i, j, 'end'))

    while i > 0 or j > 0:
        op = operations[i][j]

        if op == OP_MATCH:
            # Characters match - no operation
            edit_script.append({
                'step': step_number,
                'operation': OP_MATCH,
                'char': source[i - 1],
                'position': i - 1,
                'cost': 0,
                'description': f"MATCH '{source[i-1]}' at position {i-1}"
            })
            traceback_path.append((i - 1, j - 1, OP_MATCH))
            i -= 1
            j -= 1

        elif op == OP_REPLACE:
            # Replace source[i-1] with target[j-1]
            edit_script.append({
                'step': step_number,
                'operation': OP_REPLACE,
                'from_char': source[i - 1],
                'to_char': target[j - 1],
                'position': i - 1,
                'cost': 1,
                'description': f"REPLACE '{source[i-1]}' with '{target[j-1]}' at position {i-1}"
            })
            traceback_path.append((i - 1, j - 1, OP_REPLACE))
            i -= 1
            j -= 1

        elif op == OP_INSERT:
            # Insert target[j-1] into source
            edit_script.append({
                'step': step_number,
                'operation': OP_INSERT,
                'char': target[j - 1],
                'position': i,
                'cost': 1,
                'description': f"INSERT '{target[j-1]}' at position {i}"
            })
            traceback_path.append((i, j - 1, OP_INSERT))
            j -= 1

        elif op == OP_DELETE:
            # Delete source[i-1] from source
            edit_script.append({
                'step': step_number,
                'operation': OP_DELETE,
                'char': source[i - 1],
                'position': i - 1,
                'cost': 1,
                'description': f"DELETE '{source[i-1]}' at position {i-1}"
            })
            traceback_path.append((i - 1, j, OP_DELETE))
            i -= 1

        else:
            # Should not reach here
            break

        step_number += 1

    # Reverse edit script to get correct order
    edit_script.reverse()
    traceback_path.reverse()

    # Calculate complexity
    cells_computed = (m + 1) * (n + 1)
    traceback_steps = len(traceback_path)
    total_cost = dp[m][n]

    # Format edit script for display
    formatted_script = []
    for edit in edit_script:
        if edit['operation'] == OP_MATCH:
            formatted_script.append(
                f"{edit['step']:3d}. {edit['operation']:8s}  {edit['description']}"
            )
        elif edit['operation'] == OP_REPLACE:
            formatted_script.append(
                f"{edit['step']:3d}. {edit['operation']:8s}  {edit['description']}"
            )
        elif edit['operation'] == OP_INSERT:
            formatted_script.append(
                f"{edit['step']:3d}. {edit['operation']:8s}  {edit['description']}"
            )
        elif edit['operation'] == OP_DELETE:
            formatted_script.append(
                f"{edit['step']:3d}. {edit['operation']:8s}  {edit['description']}"
            )

    result_summary = {
        'edit_distance': total_cost,
        'source': source,
        'target': target,
        'edit_script': edit_script,
        'formatted_script': formatted_script,
        'num_operations': len([e for e in edit_script if e['operation'] != OP_MATCH]),
        'num_matches': len([e for e in edit_script if e['operation'] == OP_MATCH]),
        'time_complexity': f'O({m} x {n})',
        'space_complexity': f'O({m} x {n})',
        'cells_computed': cells_computed,
        'traceback_steps': traceback_steps
    }

    if tracer:
        tracer.stop_recording()

    return dp, traceback_path, result_summary


def get_operation_label(operation):
    """
    Get a human-readable label for an operation.

    Args:
        operation (str): Operation type constant.

    Returns:
        str: Human-readable operation label.
    """
    labels = {
        OP_INSERT: 'INSERT',
        OP_DELETE: 'DELETE',
        OP_REPLACE: 'REPLACE',
        OP_MATCH: 'MATCH',
        'end': 'END'
    }
    return labels.get(operation, operation)


def get_row_headers(source):
    """
    Generate row headers for the edit distance table.

    Row 0 is empty string, row i corresponds to source[i-1].

    Args:
        source (str): Source string.

    Returns:
        list: Row header characters.
    """
    headers = ['#']  # Empty string
    for char in source:
        headers.append(char)
    return headers


def get_col_headers(target):
    """
    Generate column headers for the edit distance table.

    Column 0 is empty string, column j corresponds to target[j-1].

    Args:
        target (str): Target string.

    Returns:
        list: Column header characters.
    """
    headers = ['#']  # Empty string
    for char in target:
        headers.append(char)
    return headers


# ---------------------------------------------------------------------------
# Self-test when run directly
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    # Test with classic example
    source = "kitten"
    target = "sitting"

    print("Testing Edit Distance Solver")
    print(f"Source: {source}")
    print(f"Target: {target}")
    print()

    dp, path, result = solve(source, target)

    print(f"Edit Distance: {result['edit_distance']}")
    print(f"Number of operations: {result['num_operations']}")
    print(f"\nEdit Script:")
    for line in result['formatted_script']:
        print(f"  {line}")
