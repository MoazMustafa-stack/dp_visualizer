"""
DP Visualizer - Main Entry Point

A CLI-based Dynamic Programming Problem Visualizer that demonstrates
0/1 Knapsack, Longest Common Subsequence (LCS), and Edit Distance algorithms
with animated table rendering and step-by-step computation visualization.

Usage:
    python main.py lcs ABCBDAB BDCABA --speed slow
    python main.py knapsack --items "A,2,6 B,3,10" --capacity 5
    python main.py editdist kitten sitting --speed fast

Author: DP Visualizer Project
"""

import argparse
import sys
import os

# Ensure we can import from the project directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from visualizer import create_visualizer
from utils.tracer import create_tracer
from problems import knapsack, lcs, edit_distance


def create_parser():
    """
    Create the argument parser with subcommands.

    Uses a parent parser approach to ensure global flags work correctly
    with subcommands.

    Returns:
        argparse.ArgumentParser: Configured argument parser.
    """
    # Parent parser for shared/global arguments
    parent_parser = argparse.ArgumentParser(add_help=False)
    parent_parser.add_argument(
        '--speed', choices=['slow', 'fast', 'instant'],
        default='slow',
        help='Animation speed (default: slow)'
    )
    parent_parser.add_argument(
        '--no-color', action='store_true',
        help='Disable colored output for plain terminals'
    )
    parent_parser.add_argument(
        '--replay', action='store_true',
        help='Enable interactive replay mode after solving'
    )
    parent_parser.add_argument(
        '--export', metavar='FILE',
        help='Export computation trace to a formatted .txt file'
    )

    parser = argparse.ArgumentParser(
        prog='dp_visualizer',
        description=(
            "DP Visualizer - Animated Dynamic Programming Problem Solver\n\n"
            "Visualize classic DP algorithms with step-by-step table animation,\n"
            "color-coded cell highlighting, and interactive replay mode."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[parent_parser],
        epilog=(
            "Examples:\n"
            "  python main.py lcs ABCBDAB BDCABA --speed slow\n"
            "  python main.py knapsack --items \"A,2,6 B,3,10 C,4,12\" --capacity 5\n"
            "  python main.py editdist algorithm altruistic --speed fast\n"
            "  python main.py lcs ABC ABC --no-color --replay\n"
            "\n"
            "For more help on a specific command:\n"
            "  python main.py lcs --help\n"
            "  python main.py knapsack --help\n"
            "  python main.py editdist --help"
        )
    )

    # Subcommands (inheriting parent parser for global flags)
    subparsers = parser.add_subparsers(dest='command', help='DP problem to solve')

    # -----------------------------------------------------------------------
    # Knapsack subcommand
    # -----------------------------------------------------------------------
    knapsack_parser = subparsers.add_parser(
        'knapsack',
        help='0/1 Knapsack problem',
        description='Solve the 0/1 Knapsack problem with animated visualization.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[parent_parser],
        epilog=(
            "Example:\n"
            "  python main.py knapsack --items \"A,2,6 B,3,10 C,4,12\" --capacity 5\n"
            "  python main.py knapsack --items \"Gold,10,60 Silver,20,100 Bronze,30,120\" --capacity 50 --speed fast"
        )
    )
    knapsack_parser.add_argument(
        '--items', required=True,
        help='Items in format: "name,weight,value name2,weight2,value2 ..."'
    )
    knapsack_parser.add_argument(
        '--capacity', type=int, required=True,
        help='Maximum weight capacity of the knapsack'
    )

    # -----------------------------------------------------------------------
    # LCS subcommand
    # -----------------------------------------------------------------------
    lcs_parser = subparsers.add_parser(
        'lcs',
        help='Longest Common Subsequence',
        description='Find the Longest Common Subsequence of two strings.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[parent_parser],
        epilog=(
            "Example:\n"
            "  python main.py lcs ABCBDAB BDCABA --speed slow\n"
            "  python main.py lcs AGGTAB GXTXAYB --speed fast\n"
            "  python main.py lcs '' ABC --speed instant"
        )
    )
    lcs_parser.add_argument(
        'str1',
        help='First input string'
    )
    lcs_parser.add_argument(
        'str2',
        help='Second input string'
    )

    # -----------------------------------------------------------------------
    # Edit Distance subcommand
    # -----------------------------------------------------------------------
    editdist_parser = subparsers.add_parser(
        'editdist',
        help='Edit Distance (Levenshtein)',
        description='Compute the minimum edit distance between two strings.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[parent_parser],
        epilog=(
            "Example:\n"
            "  python main.py editdist kitten sitting --speed slow\n"
            "  python main.py editdist saturday sunday --speed fast\n"
            "  python main.py editdist '' ABC --speed instant"
        )
    )
    editdist_parser.add_argument(
        'source',
        help='Source string to transform from'
    )
    editdist_parser.add_argument(
        'target',
        help='Target string to transform to'
    )

    return parser


def run_knapsack(args, visualizer, tracer):
    """
    Run the 0/1 Knapsack problem with visualization.

    Args:
        args: Parsed command-line arguments.
        visualizer: DPVisualizer instance.
        tracer: DPTracer instance.
    """
    try:
        items = knapsack.parse_items(args.items)
    except ValueError as e:
        visualizer.print_error(f"Invalid items format: {e}")
        print("Expected format: \"A,2,6 B,3,10 C,4,12\"")
        print("  where each item is: name,weight,value")
        sys.exit(1)

    if args.capacity < 0:
        visualizer.print_error("Capacity must be non-negative.")
        sys.exit(1)

    # Print problem banner
    visualizer.print_banner("0/1 KNAPSACK PROBLEM")
    print(f"  Items:")
    for name, weight, value in items:
        print(f"    {name}: weight={weight}, value={value}")
    print(f"  Capacity: {args.capacity}")
    print()

    # Solve the problem
    dp_table, traceback_path, result = knapsack.solve(
        items, args.capacity, tracer=tracer
    )

    # Get headers
    row_headers = knapsack.get_row_headers(items)
    col_headers = knapsack.get_col_headers(args.capacity)

    # Animate computation
    if tracer and tracer.snapshots:
        # Use tracer snapshots for animation
        for snapshot in tracer.snapshots:
            visualizer.render_snapshot(snapshot)
            if visualizer.delay > 0:
                import time
                time.sleep(visualizer.delay)
    else:
        # Fallback: just show final table
        visualizer.render_table(
            table=dp_table,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(items), args.capacity),
            filled_cells=set((i, j) for i in range(len(dp_table))
                           for j in range(len(dp_table[0])) if dp_table[i][j] is not None)
        )

    # Animate traceback
    if traceback_path:
        visualizer.animate_traceback(
            table=dp_table,
            traceback_path=[cell for cell, _, _ in traceback_path] if traceback_path and len(traceback_path[0]) == 3 else traceback_path,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(items), args.capacity),
            result_summary={
                'Max Value': result['max_value'],
                'Total Weight': result['total_weight'],
                'Selected Items': ', '.join(result['selected_items']),
                'Capacity Used': f"{result['total_weight']}/{result['capacity']}"
            }
        )

    # Print complexity summary
    complexity_info = {
        'time_complexity': result['time_complexity'],
        'space_complexity': result['space_complexity'],
        'cells_computed': result['cells_computed'],
        'traceback_steps': result['traceback_steps']
    }
    visualizer._print_complexity_summary(complexity_info)

    return dp_table, traceback_path, result


def run_lcs(args, visualizer, tracer):
    """
    Run the Longest Common Subsequence problem with visualization.

    Args:
        args: Parsed command-line arguments.
        visualizer: DPVisualizer instance.
        tracer: DPTracer instance.
    """
    str1 = args.str1
    str2 = args.str2

    # Print problem banner
    visualizer.print_banner("LONGEST COMMON SUBSEQUENCE")
    print(f"  String 1: \"{str1}\" (length: {len(str1)})")
    print(f"  String 2: \"{str2}\" (length: {len(str2)})")
    print()

    # Solve the problem
    dp_table, traceback_path, result = lcs.solve(str1, str2, tracer=tracer)

    # Get headers
    row_headers = lcs.get_row_headers(str1)
    col_headers = lcs.get_col_headers(str2)

    # Animate computation
    if tracer and tracer.snapshots:
        for snapshot in tracer.snapshots:
            visualizer.render_snapshot(snapshot)
            if visualizer.delay > 0:
                import time
                time.sleep(visualizer.delay)
    else:
        visualizer.render_table(
            table=dp_table,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(str1), len(str2)),
            filled_cells=set((i, j) for i in range(len(dp_table))
                           for j in range(len(dp_table[0])) if dp_table[i][j] is not None)
        )

    # Animate traceback
    if traceback_path:
        # Extract just the coordinates for visualization
        coords = [(row, col) for row, col, _ in traceback_path] if traceback_path and len(traceback_path[0]) == 3 else traceback_path

        visualizer.animate_traceback(
            table=dp_table,
            traceback_path=coords,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(str1), len(str2)),
            result_summary={
                'LCS': result['lcs'],
                'Length': result['length'],
                'String 1': result['str1'],
                'String 2': result['str2']
            }
        )

        # Print matched characters with direction arrows
        if result.get('direction_arrows'):
            print("\n  Matched Characters:")
            for arrow in result['direction_arrows']:
                print(f"    {arrow}")

    # Print complexity summary
    complexity_info = {
        'time_complexity': result['time_complexity'],
        'space_complexity': result['space_complexity'],
        'cells_computed': result['cells_computed'],
        'traceback_steps': result['traceback_steps']
    }
    visualizer._print_complexity_summary(complexity_info)

    return dp_table, traceback_path, result


def run_edit_distance(args, visualizer, tracer):
    """
    Run the Edit Distance problem with visualization.

    Args:
        args: Parsed command-line arguments.
        visualizer: DPVisualizer instance.
        tracer: DPTracer instance.
    """
    source = args.source
    target = args.target

    # Print problem banner
    visualizer.print_banner("EDIT DISTANCE (LEVENSHTEIN)")
    print(f"  Source: \"{source}\" (length: {len(source)})")
    print(f"  Target: \"{target}\" (length: {len(target)})")
    print()

    # Solve the problem
    dp_table, traceback_path, result = edit_distance.solve(
        source, target, tracer=tracer
    )

    # Get headers
    row_headers = edit_distance.get_row_headers(source)
    col_headers = edit_distance.get_col_headers(target)

    # Animate computation
    if tracer and tracer.snapshots:
        for snapshot in tracer.snapshots:
            visualizer.render_snapshot(snapshot)
            if visualizer.delay > 0:
                import time
                time.sleep(visualizer.delay)
    else:
        visualizer.render_table(
            table=dp_table,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(source), len(target)),
            filled_cells=set((i, j) for i in range(len(dp_table))
                           for j in range(len(dp_table[0])) if dp_table[i][j] is not None)
        )

    # Animate traceback
    if traceback_path:
        coords = [(row, col) for row, col, _ in traceback_path] if traceback_path and len(traceback_path[0]) == 3 else traceback_path

        visualizer.animate_traceback(
            table=dp_table,
            traceback_path=coords,
            row_headers=row_headers,
            col_headers=col_headers,
            optimal_cell=(len(source), len(target)),
            result_summary={
                'Edit Distance': result['edit_distance'],
                'Source': result['source'],
                'Target': result['target'],
                'Operations': result['num_operations'],
                'Matches': result['num_matches']
            }
        )

    # Print edit script
    if result.get('formatted_script'):
        print("\n  Edit Script:")
        print("  " + "-" * 50)
        for line in result['formatted_script']:
            print(f"  {line}")
        print("  " + "-" * 50)

    # Print complexity summary
    complexity_info = {
        'time_complexity': result['time_complexity'],
        'space_complexity': result['space_complexity'],
        'cells_computed': result['cells_computed'],
        'traceback_steps': result['traceback_steps']
    }
    visualizer._print_complexity_summary(complexity_info)

    return dp_table, traceback_path, result


def main():
    """
    Main entry point for the DP Visualizer CLI.

    Parses command-line arguments and dispatches to the appropriate
    problem solver with visualization.
    """
    parser = create_parser()
    args = parser.parse_args()

    # Check if a command was specified
    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Create visualizer and tracer
    visualizer = create_visualizer(no_color=args.no_color, speed=args.speed)
    tracer = create_tracer() if args.replay or args.export else None

    # Dispatch to appropriate problem solver
    try:
        if args.command == 'knapsack':
            dp_table, traceback_path, result = run_knapsack(args, visualizer, tracer)
        elif args.command == 'lcs':
            dp_table, traceback_path, result = run_lcs(args, visualizer, tracer)
        elif args.command == 'editdist':
            dp_table, traceback_path, result = run_edit_distance(args, visualizer, tracer)
        else:
            parser.print_help()
            sys.exit(1)

        # Interactive replay mode
        if args.replay and tracer:
            tracer.replay_interactive(visualizer)

        # Export trace to file
        if args.export and tracer:
            filepath = tracer.export_to_file(
                args.export,
                problem_name=args.command.upper()
            )
            if filepath:
                visualizer.print_success(f"Trace exported to: {filepath}")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        visualizer.print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
