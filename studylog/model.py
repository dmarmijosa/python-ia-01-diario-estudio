"""Reglas de dominio del registro de sesiones."""

from dataclasses import dataclass
from datetime import date
from typing import Iterable


@dataclass(frozen=True)
class Session:
    topic: str
    minutes: int
    day: date

    def __post_init__(self) -> None:
        if not isinstance(self.topic, str):
            raise ValueError("el tema debe ser texto")
        normalized_topic = self.topic.strip()
        if not 1 <= len(normalized_topic) <= 80 or not normalized_topic.isprintable():
            raise ValueError("el tema debe tener de 1 a 80 caracteres imprimibles")
        if type(self.minutes) is not int or not 1 <= self.minutes <= 1440:
            raise ValueError("los minutos deben ser un entero entre 1 y 1440")
        if type(self.day) is not date:
            raise ValueError("la fecha debe ser un día válido")
        object.__setattr__(self, "topic", normalized_topic)


def parse_day(value: str) -> date:
    try:
        parsed_day = date.fromisoformat(value)
        if parsed_day.isoformat() == value:
            return parsed_day
    except (TypeError, ValueError):
        pass
    raise ValueError("usa una fecha válida con formato AAAA-MM-DD")


def summarize(sessions: Iterable[Session]) -> dict[str, int]:
    minutes_by_topic: dict[str, int] = {}
    for session in sessions:
        minutes_by_topic[session.topic] = (
            minutes_by_topic.get(session.topic, 0) + session.minutes
        )
    return dict(sorted(minutes_by_topic.items(), key=lambda item: (-item[1], item[0])))
