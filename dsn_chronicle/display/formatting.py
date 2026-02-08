"""Display formatting utilities for DSN Chronicle."""

import os
from datetime import datetime

import wcwidth

from dsn_chronicle.core.config import (
    ANSI_ESCAPE_RE,
    REGIONAL_INDICATOR_START,
    REGIONAL_INDICATOR_END,
)


def format_rate(rate: float) -> str:
    """Format a data rate with appropriate units."""
    if rate >= 1_000_000:
        return f"{rate / 1_000_000:.2f} Mb/s"
    elif rate >= 1_000:
        return f"{rate / 1_000:.2f} kb/s"
    else:
        return f"{rate:.2f} b/s"


def is_flag_emoji_char(char: str) -> bool:
    """Check if character is a regional indicator (flag component)."""
    code = ord(char)
    return REGIONAL_INDICATOR_START <= code <= REGIONAL_INDICATOR_END


def visible_width(text: str) -> int:
    """Calculate the visible terminal width of a string.

    Accounts for:
    - ANSI escape codes (zero width)
    - Wide characters (CJK, emoji) that take 2 columns
    - Combining characters (zero width)
    - Flag emoji (regional indicator pairs) counted as 2 columns
      Note: Terminal.app has rendering quirks with flag emoji. Use --text-flags
      for perfect column alignment in horizontal display mode.
    """
    # Strip ANSI escape codes
    stripped = ANSI_ESCAPE_RE.sub('', text)

    # Calculate width using wcwidth
    width = 0
    i = 0
    chars = list(stripped)
    while i < len(chars):
        char = chars[i]

        # Handle flag emoji (regional indicator pairs)
        # Count as 2 columns - matches wcwidth, avoids blank line rendering bugs
        if is_flag_emoji_char(char) and i + 1 < len(chars) and is_flag_emoji_char(chars[i + 1]):
            width += 2
            i += 2
            continue

        w = wcwidth.wcwidth(char)
        if w >= 0:  # -1 means non-printable
            width += w
        i += 1

    return width


def pad_to_width(text: str, target_width: int) -> str:
    """Pad a string to a target visible width."""
    current_width = visible_width(text)
    if current_width < target_width:
        return text + " " * (target_width - current_width)
    return text


def get_timestamped_filename(base_name: str, extension: str, output_dir: str) -> str:
    """Generate a filename with timestamp to avoid overwrites."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(output_dir, f"{base_name}_{timestamp}.{extension}")


def clear_screen():
    """Clear the terminal screen using ANSI escape codes."""
    # ANSI escape: clear screen and move cursor to home position
    print("\033[2J\033[H", end="", flush=True)


def get_terminal_width() -> int:
    """Get terminal width, with fallback."""
    try:
        import shutil
        return shutil.get_terminal_size().columns
    except Exception:
        return 120
