"""
Core Visualizer Engine for DP Visualizer.

Provides problem-agnostic DP table rendering with animation support.
Handles cell-by-cell updates, color highlighting, auto-scaling column widths,
and clean terminal redraw using ANSI escape codes.

This module is designed to work with any DP problem that provides
a table + metadata, without knowing which specific problem it is rendering.

Author: DP Visualizer Project
"""

import os
import sys
import time

from utils.color import create_color_manager


class DPVisualizer:
    """
    Problem-agnostic DP table visualizer with animation support.

    Renders DP tables with color-coded cells showing computation progress:
    - Yellow: Currently being computed cell
    - Blue: Dependency cells
    - Green: Final optimal cell
    - Red: Traceback path

    Attributes:
        color (ColorManager): Color manager for styling output.
        speed (str): Animation speed ('slow', 'fast', 'instant').
        delay (float): Current delay between animation frames.
    """

    # Speed settings in seconds
    SPEED_SETTINGS = {
        'slow': 0.8,
        'fast': 0.2,
        'instant': 0.0
    }

    def __init__(self, no_color=False, speed='slow'):
        """
        Initialize the DP Visualizer.

        Args:
            no_color (bool): If True, disable all color output.
            speed (str): Animation speed - 'slow', 'fast', or 'instant'.
        """
        self.color = create_color_manager(no_color=no_color)
        self.speed = speed
        self.delay = self.SPEED_SETTINGS.get(speed, 0.8)

    def clear_screen(self):
        """
        Clear the terminal screen using ANSI escape codes.

        Uses \033[H to move cursor to home position and \033[J to clear
        the screen from cursor to end, providing a clean redraw.
        """
        # ANSI escape codes for clear and home
        sys.stdout.write('\033[H\033[J')
        sys.stdout.flush()

    def _calculate_cell_width(self, table):
        """
        Auto-scale cell width based on the largest value in the table.

        Ensures table alignment regardless of value magnitudes.

        Args:
            table (list): 2D list of table values.

        Returns:
            int: Calculated cell width for consistent alignment.
        """
        if not table or not table[0]:
            return 5

        max_length = 0
        for row in table:
            for val in row:
                if val is not None:
                    max_length = max(max_length, len(str(val)))

        # Add padding for brackets and spacing
        return max(max_length + 4, 5)

    def _format_cell(self, value, cell_width, cell_type='normal'):
        """
        Format a single cell with appropriate styling.

        Args:
            value: The cell value (may be None).
            cell_width (int): Width for alignment.
            cell_type (str): Type of cell styling:
                - 'normal': Regular filled cell
                - 'current': Currently being computed (yellow)
                - 'dependency': Dependency cell (blue)
                - 'optimal': Optimal result cell (green)
                - 'traceback': Traceback path cell (red)
                - 'empty': Unfilled cell

        Returns:
            str: Formatted cell string.
        """
        if value is None:
            content = '-'
        else:
            content = str(value)

        # Apply styling based on cell type
        if cell_type == 'current':
            styled = self.color.highlight_current(content)
        elif cell_type == 'dependency':
            styled = self.color.highlight_dependency(content)
        elif cell_type == 'optimal':
            styled = self.color.highlight_optimal(content)
        elif cell_type == 'traceback':
            styled = self.color.highlight_traceback(content)
        elif cell_type == 'empty':
            styled = self.color.dim(content) if hasattr(self.color, 'dim') else content
            # Apply dim styling if available
            if self.color.enabled:
                styled = f"\033[2m{content}\033[0m"
            else:
                styled = content
        else:
            styled = content

        # Center in cell width
        return styled.center(cell_width)

    def render_table(self, table, row_headers=None, col_headers=None,
                     current_cell=None, dependencies=None,
                     optimal_cell=None, traceback_path=None,
                     filled_cells=None, recurrence="", step_info=""):
        """
        Render the DP table with full styling and highlighting.

        This is the main rendering method that handles all visual aspects
        of the DP table display.

        Args:
            table (list): 2D list of DP table values.
            row_headers (list): Optional row header labels.
            col_headers (list): Optional column header labels.
            current_cell (tuple): (row, col) of cell being computed.
            dependencies (list): List of (row, col) dependency cells.
            optimal_cell (tuple): (row, col) of optimal result cell.
            traceback_path (list): List of (row, col) in traceback path.
            filled_cells (set): Set of (row, col) that have been filled.
            recurrence (str): Recurrence relation to display.
            step_info (str): Current step description.
        """
        self.clear_screen()

        # Initialize sets to avoid mutation issues
        dependencies = dependencies or []
        traceback_path = traceback_path or []
        filled_cells = filled_cells or set()

        # Convert traceback_path to set for O(1) lookup
        traceback_set = set(traceback_path)

        # Calculate cell width for alignment
        cell_width = self._calculate_cell_width(table)
        header_width = cell_width

        # Print recurrence relation banner
        if recurrence:
            print(self.color.banner("RECURRENCE RELATION"))
            print(f"  {self.color.cyan(recurrence)}\n")

        # Print step info
        if step_info:
            print(f"  {self.color.bold(step_info)}\n")

        # Print column headers
        if col_headers:
            # Print top-left corner spacer
            spacer = " " * (header_width + 2)
            header_row = spacer
            for h in col_headers:
                h_str = str(h) if h is not None else ""
                header_row += self.color.bold(h_str.center(header_width))
            print(header_row)
            print()

        # Print table rows
        for i, row in enumerate(table):
            row_str = ""

            # Add row header
            if row_headers and i < len(row_headers):
                rh = str(row_headers[i]) if row_headers[i] is not None else ""
                row_str += self.color.bold(rh.rjust(header_width)) + " |"
            else:
                row_str += " " * (header_width + 2)

            # Add cells
            for j, val in enumerate(row):
                # Determine cell type
                if current_cell == (i, j):
                    cell_type = 'current'
                elif optimal_cell == (i, j):
                    cell_type = 'optimal'
                elif (i, j) in traceback_set:
                    cell_type = 'traceback'
                elif (i, j) in dependencies:
                    cell_type = 'dependency'
                elif (i, j) in filled_cells:
                    cell_type = 'normal'
                else:
                    cell_type = 'empty'

                row_str += self._format_cell(val, cell_width, cell_type)

            print(row_str)

        # Print legend
        print("\n" + self.color.bold("Legend:"))
        print(f"  {self.color.highlight_current('[]')} Current Cell  "
              f"{self.color.highlight_dependency('()')} Dependency  "
              f"{self.color.highlight_optimal('**')} Optimal  "
              f"{self.color.highlight_traceback('><')} Traceback")

    def animate_computation(self, table_states, row_headers=None, col_headers=None,
                           recurrence="", complexity_info=None):
        """
        Animate the DP computation step by step.

        Iterates through table states, rendering each one with appropriate
        delays based on the configured speed.

        Args:
            table_states (list): List of dicts containing state info:
                - 'table': 2D list of values
                - 'current_cell': (row, col) or None
                - 'dependencies': list of (row, col)
                - 'description': step description
                - 'filled_cells': set of filled (row, col)
            row_headers (list): Optional row header labels.
            col_headers (list): Optional column header labels.
            recurrence (str): Recurrence relation formula.
            complexity_info (dict): Complexity statistics to display at end.
        """
        total_steps = len(table_states)

        for idx, state in enumerate(table_states):
            step_info = f"Step {idx + 1}/{total_steps}"
            if state.get('description'):
                step_info += f" - {state['description']}"

            self.render_table(
                table=state['table'],
                row_headers=row_headers,
                col_headers=col_headers,
                current_cell=state.get('current_cell'),
                dependencies=state.get('dependencies', []),
                filled_cells=state.get('filled_cells', set()),
                recurrence=recurrence if idx == 0 else "",
                step_info=step_info
            )

            # Delay for animation effect
            if self.delay > 0:
                time.sleep(self.delay)

        # Display final complexity summary
        if complexity_info:
            self._print_complexity_summary(complexity_info)

    def animate_traceback(self, table, traceback_path, row_headers=None,
                          col_headers=None, optimal_cell=None, result_summary=None):
        """
        Animate the traceback path after DP table is filled.

        Highlights each cell in the traceback path sequentially.

        Args:
            table (list): Final DP table.
            traceback_path (list): List of (row, col) to highlight in order.
            row_headers (list): Optional row header labels.
            col_headers (list): Optional column header labels.
            optimal_cell (tuple): The optimal cell coordinates.
            result_summary (dict): Summary info to display at end.
        """
        if not traceback_path:
            return

        # Build filled cells set (all non-None cells)
        filled_cells = set()
        for i, row in enumerate(table):
            for j, val in enumerate(row):
                if val is not None:
                    filled_cells.add((i, j))

        # Animate traceback step by step
        for idx in range(len(traceback_path)):
            current_path = traceback_path[:idx + 1]

            step_info = f"Traceback Step {idx + 1}/{len(traceback_path)}"

            self.render_table(
                table=table,
                row_headers=row_headers,
                col_headers=col_headers,
                traceback_path=current_path,
                optimal_cell=optimal_cell,
                filled_cells=filled_cells,
                step_info=step_info
            )

            if self.delay > 0:
                time.sleep(self.delay * 1.5)  # Slightly slower for traceback

        # Final render with full path
        self.render_table(
            table=table,
            row_headers=row_headers,
            col_headers=col_headers,
            traceback_path=traceback_path,
            optimal_cell=optimal_cell,
            filled_cells=filled_cells,
            step_info="Traceback Complete"
        )

        # Print result summary if provided
        if result_summary:
            self._print_result_summary(result_summary)

    def render_snapshot(self, snapshot):
        """
        Render a DPStateSnapshot object.

        Used by the tracer's interactive replay mode.

        Args:
            snapshot (DPStateSnapshot): The snapshot to render.
        """
        self.render_table(
            table=snapshot.table,
            current_cell=snapshot.current_cell,
            dependencies=snapshot.dependencies,
            filled_cells=snapshot.filled_cells,
            recurrence=snapshot.recurrence,
            step_info=f"Step {snapshot.step} - {snapshot.description}"
        )

    def _print_complexity_summary(self, info):
        """
        Print a formatted complexity summary block.

        Args:
            info (dict): Dictionary with keys:
                - time_complexity (str)
                - space_complexity (str)
                - cells_computed (int)
                - traceback_steps (int)
        """
        print("\n" + self.color.green("┌─────────────────────────────────┐"))
        print(self.color.green("│") + "  COMPLEXITY SUMMARY" + " " * 17 + self.color.green("│"))
        print(self.color.green("├─────────────────────────────────┤"))

        time_comp = info.get('time_complexity', 'N/A')
        space_comp = info.get('space_complexity', 'N/A')
        cells = info.get('cells_computed', 0)
        trace_steps = info.get('traceback_steps', 0)

        print(self.color.green("│") + f"  Time Complexity  : {time_comp:<14}" + self.color.green("│"))
        print(self.color.green("│") + f"  Space Complexity : {space_comp:<14}" + self.color.green("│"))
        print(self.color.green("│") + f"  Cells Computed   : {cells:<14}" + self.color.green("│"))
        print(self.color.green("│") + f"  Traceback Steps  : {trace_steps:<14}" + self.color.green("│"))
        print(self.color.green("└─────────────────────────────────┘"))

    def _print_result_summary(self, summary):
        """
        Print the final result summary after traceback.

        Args:
            summary (dict): Problem-specific result information.
        """
        print("\n" + self.color.banner("RESULT"))

        for key, value in summary.items():
            label = key.replace('_', ' ').title()
            print(f"  {self.color.bold(label)}: {self.color.cyan(str(value))}")

    def print_banner(self, title):
        """
        Print a styled section banner.

        Args:
            title (str): Banner title text.
        """
        print(self.color.banner(title))

    def print_error(self, message):
        """
        Print an error message in red.

        Args:
            message (str): Error message to display.
        """
        print(f"\n  {self.color.red('ERROR:')} {message}\n")

    def print_success(self, message):
        """
        Print a success message in green.

        Args:
            message (str): Success message to display.
        """
        print(f"\n  {self.color.green('SUCCESS:')} {message}\n")

    def print_info(self, message):
        """
        Print an informational message.

        Args:
            message (str): Info message to display.
        """
        print(f"  {self.color.blue('INFO:')} {message}")


def create_visualizer(no_color=False, speed='slow'):
    """
    Factory function to create a DPVisualizer instance.

    Args:
        no_color (bool): If True, disable colors.
        speed (str): Animation speed ('slow', 'fast', 'instant').

    Returns:
        DPVisualizer: Configured visualizer instance.
    """
    return DPVisualizer(no_color=no_color, speed=speed)
