from dataclasses import dataclass, field
from typing import Any
from card_model import Card


@dataclass
class DeckEntry:
    card: Card
    condition_specs: list[list[dict[str, Any]]] = field(default_factory=list)


class Deck:
    def __init__(self, name: str = "Deck", entries: list[DeckEntry] | None = None):
        self.name = name
        self.entries: list[DeckEntry] = list(entries) if entries else []
