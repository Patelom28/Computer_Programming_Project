"""Custom exceptions used by the finance tracker.

Every error that the program raises on purpose is a TrackerError, so the
GUI can catch this one class and show a friendly message instead of a
traceback.
"""


class TrackerError(Exception):
    """Base class for all errors raised on purpose by this program."""

    def __init__(self, message: str) -> None:
        self.message = message

    def __str__(self) -> str:
        return self.message


class ValidationError(TrackerError):
    """User input such as a date or an amount is missing or malformed."""


class StorageError(TrackerError):
    """A data file could not be read or written."""

