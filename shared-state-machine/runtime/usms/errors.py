"""Typed runtime failures."""


class RuntimeErrorBase(Exception):
    """Base class for runtime errors."""


class DefinitionError(RuntimeErrorBase):
    """The machine definition is invalid or outside this runtime profile."""


class ExecutionConflict(RuntimeErrorBase):
    """More than one transition remains without a declared resolution."""


class GuardEvaluationError(RuntimeErrorBase):
    """A guard evaluator failed."""


class ActionExecutionError(RuntimeErrorBase):
    """An action failed before the state configuration was committed."""


class MicrostepLimitExceeded(RuntimeErrorBase):
    """Run-to-completion exceeded its configured microstep bound."""


class IdempotencyConflict(RuntimeErrorBase):
    """An event identifier was reused with a different immutable payload."""
