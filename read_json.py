import json
from pathlib import Path
from typing import Any
from card_model import Card, DieCondition, BonusRule


def deck_from_json(path: str) -> tuple[str, list[Card]]:
    try:
        file = Path("deck_collection/" + path)
    except:
        raise ValueError("path provided doesn't exist")

    data = json.loads(file.read_text())
    deck_name = data.get("deck_name", "Deck")
    cards = [
        card_from_json(json.dumps(card_payload))
        for card_payload in data.get("cards", [])
    ]
    return deck_name, cards


from typing import Any, Callable


def compile_condition(spec: dict[str, Any]) -> tuple[str, Callable[[int], bool]]:
    op = spec["op"]
    name = spec.get("name", op)

    if op == "mod_eq":
        divisor = spec["divisor"]
        remainder = spec.get("remainder", 0)
        return name, lambda a, d=divisor, r=remainder: a % d == r
    if op == "eq":
        value = spec["value"]
        return name, lambda a, v=value: a == v
    if op == "gte":
        value = spec["value"]
        return name, lambda a, v=value: a >= v
    if op == "gt":
        value = spec["value"]
        return name, lambda a, v=value: a > v
    if op == "lte":
        value = spec["value"]
        return name, lambda a, v=value: a <= v
    if op == "lt":
        value = spec["value"]
        return name, lambda a, v=value: a < v

    raise ValueError(f"Unsupported condition operation: {op}")


def card_from_json(raw: str) -> Card:
    data = json.loads(raw)
    bonuses = []
    b: dict
    for b in data.get("bonuses", []):
        cond_items: list[DieCondition] = []
        for c in b.get("conditions", []):
            bonus_name, check_condition = compile_condition(c["check"])
            cond_items.append(
                DieCondition(
                    check=check_condition,
                    multiplier=c.get("multiplier", 1),
                    flat_bonus=c.get("flat_bonus", 0),
                    name = bonus_name
                )
            )
        conds = tuple(cond_items)
        bonuses.append(
            BonusRule(
                conditions=conds,
                match_kind=b.get("match_kind", "per-die"),
                min_group_size=b.get("min_group_size", 2),
                flat_bonus=b.get("flat_bonus", 0),
                stack_groups=b.get("stack_groups", True),
                effect=b.get("effect", None),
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
        roll_cap=data.get("roll_cap"),
    )

    if "current_rolls" in data and len(data["current_rolls"]) == len(card.dice):
        card.current_rolls = list(data["current_rolls"])
    return card
