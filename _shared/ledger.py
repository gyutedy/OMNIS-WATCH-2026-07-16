"""
OMNIS-WATCH V1 — Gestion du Ledger
Lecture, écriture et mise à jour du ledger.json.
"""
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

from _shared.schema import CodexSpecification, GateRecord


def load_ledger(ledger_path: str | Path) -> CodexSpecification:
    """Charge et valide le ledger.json."""
    path = Path(ledger_path)
    if not path.exists():
        raise FileNotFoundError(f"Ledger introuvable : {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return CodexSpecification(**data)


def save_ledger(ledger: CodexSpecification, ledger_path: str | Path) -> None:
    """Sauvegarde le ledger validé en JSON."""
    path = Path(ledger_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ledger.model_dump(), f, indent=2, ensure_ascii=False)


def update_gate(
    ledger: CodexSpecification,
    gate_number: int,
    decision: str,
    notes: Optional[str] = None,
) -> CodexSpecification:
    """Met à jour le statut d'une Porte dans le ledger."""
    now = datetime.now(timezone.utc).isoformat()
    for gate in ledger.gate_history:
        if gate.gate == gate_number:
            gate.timestamp = now
            gate.decision = decision
            gate.notes = notes
            break
    else:
        ledger.gate_history.append(GateRecord(
            gate=gate_number,
            timestamp=now,
            decision=decision,
            notes=notes,
        ))
    return ledger


def advance_state(ledger: CodexSpecification, new_state: str) -> CodexSpecification:
    """Fait avancer l'état du pipeline dans le ledger."""
    ledger.state = new_state
    return ledger
