from collections import Counter
from dataclasses import dataclass
from typing import Callable, Literal

MatchKind = Literal[
    "per-die",
    "duplicates",
    "all-match",
    "all-unique",
    "extreme-high",
    "extreme-low",
    "straight",
    "last-stand",
]


@dataclass(frozen=True)
class DieCondition:
    check: Callable[[int], bool]
    name: str | None = None


@dataclass(frozen=True)
class BonusRule:
    name: str = "Bonus Rule"
    conditions: tuple[DieCondition, ...] = ()
    match_kind: MatchKind = "per-die"
    min_group_size: int = 2
    multiplier: int = 1
    flat_bonus: int = 0
    stack_groups: bool = True


def pass_conditions(value: int, rule: BonusRule):
    return any(cond.check(value) for cond in rule.conditions)


def find_matches(card: dict, rolls: list[int], rule: BonusRule): # type: ignore
    kind = rule.match_kind

    if kind == "per-die":
        if not rule.conditions:
            return 0

        rule_matches = sum(1 for roll in rolls if pass_conditions(roll, rule))
        return rule_matches if rule.stack_groups else int(rule_matches) > 0

    if kind == "duplicates":
        counts = Counter(rolls)
        groups = [
            val
            for val, count in counts.items()
            if count >= rule.min_group_size
            and (not rule.conditions or pass_conditions(val, rule))
        ]

        return len(groups) if rule.stack_groups else int(len(groups) > 0)

    if kind == "all-match":
        same_values = len(rolls) >= rule.min_group_size and len(set(rolls)) == 1

        if not same_values:
            return 0
        if not rule.conditions:
            return 1
        return int(all(pass_conditions(roll, rule) for roll in rolls))

    if kind == "all-unique":
        unique_values = len(rolls) > 1 and len(set(rolls)) == len(rolls)

        if not unique_values:
            return 0
        if not rule.conditions:
            return 1
        return int(all(pass_conditions(roll, rule) for roll in rolls))

    if kind == "extreme-high":
        high_roll = max(rolls)

        return int(pass_conditions(high_roll, rule))

    if kind == "extreme-low":
        low_roll = min(rolls)

        return int(pass_conditions(low_roll, rule))

    if kind == "straight":
        unique_sorted_rolls = sorted(set(rolls))

        is_run = len(unique_sorted_rolls) >= 2 and unique_sorted_rolls == list(
            range(
                unique_sorted_rolls[0],
                unique_sorted_rolls[0] + len(unique_sorted_rolls),
            )
        )

        if not is_run:
            return 0
        if not rule.conditions:
            return 1

        return int(all(pass_conditions(unique, rule) for unique in unique_sorted_rolls))

    if kind == "last-stand":
        if card.get("durability") != 1:
            return 0
        if not rule.conditions:
            return 1
        return int(any(pass_conditions(roll, rule) for roll in rolls))

    return 0


def evaluate_bonuses(card: dict, rolls: list[int], bonuses: list[BonusRule]): # type: ignore
    total = sum(rolls)
    triggered: list[str] = []

    for bonus in bonuses:
        hits = find_matches(card, rolls, bonus)
        if hits <= 0:
            continue

        mult = bonus.multiplier**hits
        flat = bonus.flat_bonus * hits
        total = int(total * mult + flat)

        cond_names = ", ".join(c.name or "unnamed" for c in bonus.conditions)
        triggered.append(
            f"{bonus.name} ({bonus.match_kind} [{cond_names}] x{mult} + {flat})"
        )

    return total, triggered
