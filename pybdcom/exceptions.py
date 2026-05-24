"""Custom exceptions raised by pybdcom."""


class BDCOMError(Exception):
    """Base class for pybdcom errors."""


class BDCOMParseError(BDCOMError):
    """Raised when a TextFSM template fails to parse expected output."""
