import json
from pathlib import Path
from typing import Any, Callable
from models.card_model import Card
from abilities.bonus_rules import BonusRule, DieCondition

def deck_from_json(path: str) -> tuple[str, list[Card]]:
    file = Path("deck_collection") / path
    if not file.exists():
        raise ValueError(f"path provided doesn't exist: {file}")

    data = json.loads(file.read_text(encoding="utf-8"))
    deck_name = data.get("deck_name", "Deck")
    cards = [
        card_from_json(json.dumps(card_payload))
        for card_payload in data.get("cards", [])
    ]
    return deck_name, cards


def compile_condition(spec: dict[str, Any]) -> tuple[str, Callable[[int], bool]]:
    op = spec["op"]
    name = spec.get("name", op)

    if op in ("mod_eq", "%"):
        divisor = spec.get("divisor", 1)
        remainder = spec.get("remainder", 0)
        return name, lambda a, d=divisor, r=remainder: a % d == r
    if op in ("eq", "=="):
        value = spec.get("value")
        return name, lambda a, v=value: a == v
    if op in ("gte", ">="):
        value = spec.get("value")
        return name, lambda a, v=value: a >= v
    if op in ("gt", ">"):
        value = spec.get("value")
        return name, lambda a, v=value: a > v
    if op in ("lte", "<="):
        value = spec.get("value")
        return name, lambda a, v=value: a <= v
    if op in ("lt", "<"):
        value = spec.get("value")
        return name, lambda a, v=value: a < v

    raise ValueError(f"Unsupported condition operation: {op}")


def card_from_json(raw: str) -> Card:
    data = json.loads(raw)
    bonuses: list[BonusRule] = []

    for b in data.get("bonuses", []):
        cond_items: list[DieCondition] = []
        for c in b.get("conditions", []):
            check_spec = c["check"] if isinstance(c, dict) and "check" in c else c
            condition_name, check_condition = compile_condition(check_spec)
            cond_items.append(
                DieCondition(
                    check=check_condition,
                    name=(
                        c.get("name", condition_name) if isinstance(c, dict) else condition_name
                    ),
                )
            )

        bonuses.append(
            BonusRule(
                name=b.get("name", "Bonus Rule"),
                conditions=tuple(cond_items),
                match_kind=b.get("match_kind", "per-die"),
                min_group_size=b.get("min_group_size", 2),
                multiplier=b.get("multiplier", 1),
                flat_bonus=b.get("flat_bonus", 0),
                stack_groups=b.get("stack_groups", True),
            )
        )

    card = Card(
        name=data.get("name"),
        rarity=data.get("rarity", "common"),
        points=data.get("points", 0),
        attribute=data.get("attribute", "ATTACK"),
        durability=data.get("durability", 1),
        dice_sides=data.get("dice_sides", [1]),
        bonuses=bonuses,
        effect=data.get("effect"),
        special=data.get("special"),
        roll_cap=data.get("roll_cap"),
    )

    if "current_rolls" in data and len(data["current_rolls"]) == len(card.dice):
        card.current_rolls = list(data["current_rolls"])

    return card
