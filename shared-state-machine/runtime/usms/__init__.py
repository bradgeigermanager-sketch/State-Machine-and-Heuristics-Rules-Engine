"""Universal State-Machine reference runtime."""

from .engine import MachineEngine
from .errors import DefinitionError, ExecutionConflict, GuardEvaluationError, MicrostepLimitExceeded, RuntimeErrorBase
from .journal import InMemoryJournal, JsonlJournal
from .models import DispatchResult, Event, GuardResult

__all__ = [
    "MachineEngine", "Event", "GuardResult", "DispatchResult",
    "InMemoryJournal", "JsonlJournal", "DefinitionError",
    "ExecutionConflict", "GuardEvaluationError", "MicrostepLimitExceeded", "RuntimeErrorBase",
]
