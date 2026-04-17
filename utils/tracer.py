"""
Tracer module for DP Visualizer.

Records every state of the DP table as a snapshot during computation,
allowing for step-by-step replay, manual stepping through states,
and export of the complete animation to a formatted text file.

This module is problem-agnostic and works with any DP problem that
provides table states in the expected format.

Author: DP Visualizer Project
"""

import os
import time
from datetime import datetime


class DPStateSnapshot:
    """
    Represents a single snapshot of the DP table at a specific moment.

    Each snapshot captures the complete state of the table, which cell
    is currently being computed, which cells are dependencies, and any
    additional metadata for rendering.

    Attributes:
        step (int): The step number in the computation sequence.
        table (list): 2D list representing the DP table values.
        current_cell (tuple): (row, col) of the cell being computed.
        dependencies (list): List of (row, col) tuples this cell depends on.
        description (str): Human-readable description of this step.
        recurrence (str): The recurrence relation being applied.
        filled_cells (set): Set of (row, col) tuples that have been filled.
    """

    def __init__(self, step, table, current_cell, dependencies,
                 description="", recurrence="", filled_cells=None):
        """
        Initialize a DP state snapshot.

        Args:
            step (int): Step number in computation sequence.
            table (list): 2D list of current DP table values.
            current_cell (tuple): (row, col) being computed, or None.
            dependencies (list): List of (row, col) dependency cells.
            description (str): Description of this computation step.
            recurrence (str): Recurrence relation formula.
            filled_cells (set): Set of already filled cell coordinates.
        """
        self.step = step
        # Deep copy the table to avoid reference issues
        self.table = [row[:] for row in table]
        self.current_cell = current_cell
        self.dependencies = dependencies or []
        self.description = description
        self.recurrence = recurrence
        self.filled_cells = filled_cells or set()
        self.timestamp = datetime.now().isoformat()


class DPTracer:
    """
    Traces and records DP computation for replay and export.

    This class maintains a complete history of the DP computation,
    allowing users to:
    - Replay the computation step by step
    - Manually step through each state
    - Export all states to a formatted text file

    Attributes:
        snapshots (list): List of DPStateSnapshot objects.
        is_recording (bool): Whether currently recording.
    """

    def __init__(self):
        """Initialize the DP tracer with empty snapshot list."""
        self.snapshots = []
        self.is_recording = False
        self._step_counter = 0

    def start_recording(self):
        """Start recording DP computation states."""
        self.is_recording = True
        self._step_counter = 0
        self.snapshots = []

    def stop_recording(self):
        """Stop recording DP computation states."""
        self.is_recording = False

    def record_state(self, table, current_cell=None, dependencies=None,
                     description="", recurrence="", filled_cells=None):
        """
        Record a snapshot of the current DP state.

        Args:
            table (list): 2D list of current DP table values.
            current_cell (tuple): (row, col) being computed, or None.
            dependencies (list): List of (row, col) dependency cells.
            description (str): Description of this computation step.
            recurrence (str): Recurrence relation formula.
            filled_cells (set): Set of already filled cell coordinates.
        """
        if not self.is_recording:
            return

        self._step_counter += 1
        snapshot = DPStateSnapshot(
            step=self._step_counter,
            table=table,
            current_cell=current_cell,
            dependencies=dependencies or [],
            description=description,
            recurrence=recurrence,
            filled_cells=filled_cells or set()
        )
        self.snapshots.append(snapshot)

    def get_snapshot(self, step):
        """
        Get a specific snapshot by step number.

        Args:
            step (int): The step number to retrieve (1-indexed).

        Returns:
            DPStateSnapshot or None: The requested snapshot, or None if not found.
        """
        if 1 <= step <= len(self.snapshots):
            return self.snapshots[step - 1]
        return None

    def replay_interactive(self, visualizer, delay=0.5):
        """
        Interactive replay mode - step through snapshots with Enter key.

        Allows the user to manually control the animation by pressing
        Enter to advance to the next step. Press 'q' to quit replay.

        Args:
            visualizer: The visualizer instance to use for rendering.
            delay (float): Delay between auto-advance steps (if implemented).
        """
        if not self.snapshots:
            print("\n[Tracer] No snapshots to replay.")
            return

        print("\n" + "=" * 50)
        print("  INTERACTIVE REPLAY MODE")
        print("  Press ENTER to step forward, 'q' to quit")
        print("=" * 50)

        current_step = 0
        while current_step < len(self.snapshots):
            snapshot = self.snapshots[current_step]

            # Render the current snapshot
            visualizer.render_snapshot(snapshot)

            # Show progress
            progress = f"\n  Step {snapshot.step}/{len(self.snapshots)}"
            if snapshot.description:
                progress += f" - {snapshot.description}"
            print(progress)

            # Wait for user input
            try:
                user_input = input("  [Enter=Next, q=Quit] ")
                if user_input.lower() == 'q':
                    print("  Replay aborted.")
                    return
            except (EOFError, KeyboardInterrupt):
                print("\n  Replay interrupted.")
                return

            current_step += 1

        print("\n  Replay complete!")

    def export_to_file(self, filepath, problem_name="DP Problem"):
        """
        Export all snapshots to a formatted text file.

        Creates a detailed text file containing all computation steps,
        useful for documentation and offline analysis.

        Args:
            filepath (str): Path to the output file.
            problem_name (str): Name of the problem for the header.

        Returns:
            str: Absolute path to the exported file.
        """
        if not self.snapshots:
            print("[Tracer] No snapshots to export.")
            return None

        # Ensure directory exists
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            # Write header
            f.write("=" * 70 + "\n")
            f.write(f"  DP VISUALIZER - COMPUTATION TRACE\n")
            f.write(f"  Problem: {problem_name}\n")
            f.write(f"  Total Steps: {len(self.snapshots)}\n")
            f.write(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")

            # Write each snapshot
            for snapshot in self.snapshots:
                f.write(f"{'-' * 70}\n")
                f.write(f"STEP {snapshot.step}\n")
                f.write(f"{'-' * 70}\n")

                if snapshot.description:
                    f.write(f"Description: {snapshot.description}\n")
                if snapshot.recurrence:
                    f.write(f"Recurrence: {snapshot.recurrence}\n")
                if snapshot.current_cell:
                    f.write(f"Current Cell: {snapshot.current_cell}\n")
                if snapshot.dependencies:
                    deps = ", ".join([f"({r},{c})" for r, c in snapshot.dependencies])
                    f.write(f"Dependencies: {deps}\n")

                f.write("\nTable State:\n")

                # Write table in a readable format
                table = snapshot.table
                if table and table[0]:
                    # Calculate column widths for alignment
                    flat_values = []
                    for row in table:
                        for val in row:
                            flat_values.append(str(val if val is not None else '-'))
                    max_len = max(len(v) for v in flat_values) if flat_values else 3
                    cell_width = max(max_len + 2, 4)

                    for i, row in enumerate(table):
                        row_str = ""
                        for j, val in enumerate(row):
                            cell_str = str(val if val is not None else '-')

                            # Mark special cells
                            if snapshot.current_cell == (i, j):
                                cell_str = f"[{cell_str}]"
                            elif (i, j) in snapshot.dependencies:
                                cell_str = f"({cell_str})"
                            elif (i, j) in snapshot.filled_cells:
                                cell_str = f" {cell_str} "
                            else:
                                cell_str = f" {cell_str} "

                            row_str += cell_str.center(cell_width)
                        f.write(f"  {row_str}\n")

                f.write("\n")

            # Write footer
            f.write("=" * 70 + "\n")
            f.write(f"  END OF TRACE - {len(self.snapshots)} steps recorded\n")
            f.write("=" * 70 + "\n")

        return os.path.abspath(filepath)

    def get_statistics(self):
        """
        Get statistics about the recorded computation.

        Returns:
            dict: Dictionary containing computation statistics.
        """
        if not self.snapshots:
            return {
                'total_steps': 0,
                'total_cells': 0,
                'table_dimensions': (0, 0)
            }

        last_snapshot = self.snapshots[-1]
        table = last_snapshot.table

        return {
            'total_steps': len(self.snapshots),
            'total_cells': sum(1 for row in table for val in row if val is not None),
            'table_dimensions': (len(table), len(table[0]) if table else 0),
            'filled_cells_count': len(last_snapshot.filled_cells)
        }


def create_tracer():
    """
    Factory function to create a new DPTracer instance.

    Returns:
        DPTracer: New tracer instance ready for recording.
    """
    return DPTracer()
