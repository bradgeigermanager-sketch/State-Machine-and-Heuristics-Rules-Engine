"""Universal State-Machine reference runtime."""

from .engine import MachineEngine
from .errors import DefinitionError, ExecutionConflict, GuardEvaluationError, IdempotencyConflict, MicrostepLimitExceeded, RuntimeErrorBase
from .journal import InMemoryJournal, JsonlJournal
from .formal_logic import (
    atoms, counterexample, entails, equivalent, evaluate, evaluate_three_valued,
    is_contradiction, is_satisfiable, is_tautology,
)
from .predicate_logic import evaluate_finite, find_witness
from .models import DispatchResult, Event, GuardResult
from .postgres import PostgresRuntimeAdapter
from .verification import HmacAttestationVerifier

__all__ = [
    "MachineEngine", "Event", "GuardResult", "DispatchResult", "PostgresRuntimeAdapter",
    "InMemoryJournal", "JsonlJournal", "DefinitionError", "HmacAttestationVerifier",
    "atoms", "evaluate", "evaluate_three_valued", "is_satisfiable",
    "is_tautology", "is_contradiction", "entails", "counterexample", "equivalent",
    "evaluate_finite", "find_witness",
    "ExecutionConflict", "GuardEvaluationError", "IdempotencyConflict", "MicrostepLimitExceeded", "RuntimeErrorBase",
]
