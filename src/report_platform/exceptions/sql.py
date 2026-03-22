from .base import RedReportingError


class SqlSafetyError(RedReportingError):
    """Raised when SQL text violates read-only policy."""
