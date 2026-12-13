"""Punto de entrada: python -m studylog."""

import argparse
from datetime import date
from pathlib import Path
import sys

from .model import Session, parse_day, summarize
from .storage import load_sessions, save_sessions


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Registra tus minutos de estudio")
    parser.add_argument("--store", type=Path, default=Path(".study-sessions.json"),
                        help="ruta del archivo JSON (por defecto: .study-sessions.json)")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="añade una sesión de estudio")
    add.add_argument("topic", help="tema de la sesión")
    add.add_argument("minutes", type=int, help="duración en minutos")
    add.add_argument("--date", metavar="AAAA-MM-DD", help="fecha local (por defecto: hoy)")
    commands.add_parser("list", help="muestra las sesiones por fecha")
    commands.add_parser("summary", help="muestra los minutos por tema")
    return parser


def main(arguments: list[str] | None = None) -> int:
    options = create_parser().parse_args(arguments)
    try:
        if options.command == "add":
            day = date.today() if options.date is None else parse_day(options.date)
            session = Session(options.topic, options.minutes, day)
            sessions = load_sessions(options.store)
            save_sessions(options.store, [*sessions, session])
            print(f"Guardado: {session.day.isoformat()} | {session.topic} | {session.minutes} min")
            return 0
        sessions = load_sessions(options.store)
        if not sessions:
            print("No hay sesiones registradas.")
        elif options.command == "list":
            for session in sorted(sessions, key=lambda session: session.day):
                print(f"{session.day.isoformat()} | {session.topic} | {session.minutes} min")
        else:
            minutes_by_topic = summarize(sessions)
            for topic, minutes in minutes_by_topic.items():
                print(f"{topic}: {minutes} min")
            session_count = len(sessions)
            session_label = "sesión" if session_count == 1 else "sesiones"
            print(f"Total: {sum(minutes_by_topic.values())} min ({session_count} {session_label})")
        return 0
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
