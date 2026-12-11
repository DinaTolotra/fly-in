"""Format application error messages."""


class Logger:
    """Print formatted application errors."""

    def __init__(self) -> None:
        """Initialize the stateless logger."""
        pass

    def print_error(self, msg: str) -> None:
        """Print an error message to standard output."""
        print(f"\nERROR: {msg}")
