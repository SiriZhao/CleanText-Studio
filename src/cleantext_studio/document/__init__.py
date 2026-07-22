"""Unified, compatibility-safe document structure recovery pipeline."""

from .ast import DocumentNode, DocumentTree
from .engine import SmartDocumentEngine
from .parity import ParityRecord, parity_records
from .parser import DocumentParser
from .recovery import StructureRecoveryEngine
from .validator import StructuralValidator

__all__ = [
    "DocumentNode",
    "DocumentTree",
    "DocumentParser",
    "ParityRecord",
    "parity_records",
    "StructureRecoveryEngine",
    "StructuralValidator",
    "SmartDocumentEngine",
]
