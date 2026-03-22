from .base import RedReportingError


class DeliveryError(RedReportingError):
    """Raised when Telegram delivery fails."""
