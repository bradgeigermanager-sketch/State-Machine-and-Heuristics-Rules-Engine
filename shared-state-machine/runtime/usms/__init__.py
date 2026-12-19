"""Universal State-Machine reference runtime."""

from .engine import MachineEngine
from .errors import DefinitionError, ExecutionConflict, GuardEvaluationError, IdempotencyConflict, MicrostepLimitExceeded, RuntimeErrorBase
from .journal import InMemoryJournal, JsonlJournal
from .models import DispatchResult, Event, GuardResult
from .postgres import PostgresRuntimeAdapter

__all__ = [
    "MachineEngine", "Event", "GuardResult", "DispatchResult", "PostgresRuntimeAdapter",
    "InMemoryJournal", "JsonlJournal", "DefinitionError",
    "ExecutionConflict", "GuardEvaluationError", "IdempotencyConflict", "MicrostepLimitExceeded", "RuntimeErrorBase",
]
