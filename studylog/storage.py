"""Persistencia local con validación y reemplazo atómico."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .model import Session, parse_day


def load_sessions(store_path: Path) -> list[Session]:
    try:
        serialized_sessions = store_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    try:
        records = json.loads(serialized_sessions)
        if not isinstance(records, list):
            raise ValueError("se esperaba una lista de sesiones")
        sessions = []
        for record_number, record in enumerate(records, start=1):
            if not isinstance(record, dict) or set(record) != {"topic", "minutes", "day"}:
                raise ValueError(f"registro {record_number}: campos inesperados")
            try:
                sessions.append(
                    Session(record["topic"], record["minutes"], parse_day(record["day"]))
                )
            except ValueError as error:
                raise ValueError(f"registro {record_number}: {error}") from error
        return sessions
    except ValueError as error:
        raise ValueError(f"el archivo de sesiones no es válido: {error}") from error


def save_sessions(store_path: Path, sessions: list[Session]) -> None:
    records = [
        {"topic": session.topic, "minutes": session.minutes, "day": session.day.isoformat()}
        for session in sessions
    ]
    temporary_path: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=store_path.parent,
            prefix=store_path.name + ".", suffix=".tmp", delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(records, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        temporary_path.replace(store_path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
