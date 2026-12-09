"""Business-rule errors. The message is shown to the user, so it is written in Spanish."""


class BusinessError(Exception):
    """Raised when a business rule is violated."""
