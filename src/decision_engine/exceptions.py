"""Domain-specific errors raised by the state-machine core."""


class StateMachineError(Exception):
    """Base class for state-machine errors."""


class InvalidTransition(StateMachineError):
    """The requested event is not permitted from the current state."""


class GuardRejected(StateMachineError):
    """A transition guard or authorization requirement was not satisfied."""


class StaleVersion(StateMachineError):
    """The command was created against an obsolete aggregate version."""


class IdempotencyConflict(StateMachineError):
    """An idempotency key was reused for a materially different command."""


class CaseNotFound(StateMachineError):
    """The requested case does not exist in the event store."""
