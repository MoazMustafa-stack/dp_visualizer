"""
Color utility module for DP Visualizer.

Provides ANSI color code handling with automatic fallback for terminals
that do not support colors. Attempts to use colorama if available,
otherwise falls back to plain ANSI escape codes or no colors at all
when --no-color is specified.

Author: DP Visualizer Project
"""

import os
import sys

# ---------------------------------------------------------------------------
# Try to import colorama for cross-platform color support
# ---------------------------------------------------------------------------
try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
    _COLORAMA_AVAILABLE = True
except ImportError:
    _COLORAMA_AVAILABLE = False


class ColorManager:
    """
    Manages ANSI color codes with fallback support.

    This class provides a unified interface for colored terminal output.
    It automatically detects color support and disables colors when:
    - The --no-color flag is passed
    - The NO_COLOR environment variable is set
    - The terminal does not support ANSI codes (Windows without colorama)
    - The output is being piped to a file

    Attributes:
        enabled (bool): Whether colors are currently enabled.
    """

    # ANSI color codes (used when colorama is not available)
    _ANSI_COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'bg_red': '\033[41m',
        'bg_green': '\033[42m',
        'bg_yellow': '\033[43m',
        'bg_blue': '\033[44m',
    }

    def __init__(self, force_no_color=False):
        """
        Initialize the ColorManager.

        Args:
            force_no_color (bool): If True, disable colors regardless of
                terminal support. Used when --no-color flag is passed.
        """
        self.enabled = self._detect_color_support() and not force_no_color

    def _detect_color_support(self):
        """
        Detect if the terminal supports ANSI color codes.

        Returns:
            bool: True if colors are supported, False otherwise.
        """
        # Check for NO_COLOR environment variable (standard convention)
        if os.environ.get('NO_COLOR'):
            return False

        # Check if stdout is a TTY (not piped)
        if not sys.stdout.isatty():
            return False

        # On Windows, colors require colorama or modern Windows Terminal
        if sys.platform == 'win32' and not _COLORAMA_AVAILABLE:
            # Modern Windows 10+ supports ANSI, but we play it safe
            return 'WT_SESSION' in os.environ or 'ANSICON' in os.environ

        return True

    def colorize(self, text, color):
        """
        Wrap text with color codes if colors are enabled.

        Args:
            text (str): The text to colorize.
            color (str): The color name (e.g., 'red', 'green', 'yellow').

        Returns:
            str: Colorized text if enabled, plain text otherwise.
        """
        if not self.enabled:
            return str(text)

        if _COLORAMA_AVAILABLE:
            color_map = {
                'red': Fore.RED,
                'green': Fore.GREEN,
                'yellow': Fore.YELLOW,
                'blue': Fore.BLUE,
                'magenta': Fore.MAGENTA,
                'cyan': Fore.CYAN,
                'white': Fore.WHITE,
                'bold': Style.BRIGHT,
                'reset': Style.RESET_ALL,
            }
            code = color_map.get(color, '')
            reset = Style.RESET_ALL if code else ''
            return f"{code}{text}{reset}"
        else:
            code = self._ANSI_COLORS.get(color, '')
            reset = self._ANSI_COLORS['reset'] if code else ''
            return f"{code}{text}{reset}"

    # Convenience methods for common colors
    def red(self, text):
        """Return text in red color."""
        return self.colorize(text, 'red')

    def green(self, text):
        """Return text in green color."""
        return self.colorize(text, 'green')

    def yellow(self, text):
        """Return text in yellow color."""
        return self.colorize(text, 'yellow')

    def blue(self, text):
        """Return text in blue color."""
        return self.colorize(text, 'blue')

    def magenta(self, text):
        """Return text in magenta color."""
        return self.colorize(text, 'magenta')

    def cyan(self, text):
        """Return text in cyan color."""
        return self.colorize(text, 'cyan')

    def bold(self, text):
        """Return text in bold/bright style."""
        return self.colorize(text, 'bold')

    def highlight_current(self, text):
        """
        Highlight the currently being computed cell.

        Uses yellow background to draw attention to the active cell
        during DP table animation.

        Args:
            text: The cell value to highlight.

        Returns:
            str: Highlighted text string.
        """
        if not self.enabled:
            return f"[{text}]"
        return self.yellow(f"[{text}]")

    def highlight_dependency(self, text):
        """
        Highlight cells that the current computation depends on.

        Uses blue/cyan color to indicate dependency cells that contribute
        to the current DP value.

        Args:
            text: The cell value to highlight.

        Returns:
            str: Highlighted text string.
        """
        if not self.enabled:
            return f"({text})"
        return self.blue(f"({text})")

    def highlight_optimal(self, text):
        """
        Highlight the final optimal cell (result).

        Uses green color to indicate the cell containing the optimal
        solution value.

        Args:
            text: The cell value to highlight.

        Returns:
            str: Highlighted text string.
        """
        if not self.enabled:
            return f"**{text}**"
        return self.green(f"**{text}**")

    def highlight_traceback(self, text):
        """
        Highlight cells on the traceback path.

        Uses red color to trace back the path from the optimal cell
        to reconstruct the solution.

        Args:
            text: The cell value to highlight.

        Returns:
            str: Highlighted text string.
        """
        if not self.enabled:
            return f">>{text}<<"
        return self.red(f">>{text}<<")

    def banner(self, text):
        """
        Create a styled banner for section headers.

        Args:
            text: The banner text.

        Returns:
            str: Styled banner string.
        """
        if not self.enabled:
            return f"\n{'=' * 50}\n{text}\n{'=' * 50}"
        return f"\n{self.cyan('=' * 50)}\n{self.bold(self.cyan(text))}\n{self.cyan('=' * 50)}"


def create_color_manager(no_color=False):
    """
    Factory function to create a ColorManager instance.

    Args:
        no_color (bool): If True, force disable colors.

    Returns:
        ColorManager: Configured color manager instance.
    """
    return ColorManager(force_no_color=no_color)
