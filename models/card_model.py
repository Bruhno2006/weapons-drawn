from collections import Counter
import random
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


class Card:
    def __init__(
        self,
        name: str,
        rarity: str = "common",
        points: int = 0,
        attribute: str = "ATTACK",
        durability: int = 1,
        dice_sides: list[int] | None = None,
        bonuses: list[BonusRule] | None = None,
        special: str | None = None,
        effect: str | None = None,
        roll_cap: int | None = None,
    ):
        self.name = name
        self.rarity = rarity
        self.points = points
        self.attribute = attribute
        self.durability = durability
        self.dice = [0] if dice_sides is None else dice_sides
        self.__bonuses = list(bonuses) if bonuses is not None else []
        self.last_triggered_bonuses = []
        self.__special = special
        self.__effect = effect
        self.__roll_cap = None
        if roll_cap is not None:
            self.cap = roll_cap

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, name: str):
        if not isinstance(name, str):
            raise ValueError("string name is expected")
        self.__name = name

    @property
    def rarity(self) -> str:
        return self.__rarity

    @rarity.setter
    def rarity(self, rarity: str):
        if not isinstance(rarity, str):
            raise ValueError("string rarity is expected")
        self.__rarity = rarity.lower()

    @property
    def points(self) -> int:
        return self.__points

    @points.setter
    def points(self, points: int):
        if not isinstance(points, int) or isinstance(points, bool) or points < 0:
            raise ValueError("positive integer points is expected")
        self.__points = points

    @property
    def attribute(self) -> str:
        return self.__attribute

    @attribute.setter
    def attribute(self, attribute: str):
        if not isinstance(attribute, str):
            raise ValueError("string attribute is expected")
        self.__attribute = attribute

    @property
    def durability(self) -> int:
        return self.__durability

    @durability.setter
    def durability(self, durability: int):
        if not isinstance(durability, int) or isinstance(durability, bool):
            raise ValueError("integer durability is expected")
        self.__durability = durability

    @property
    def current_rolls(self) -> list[int]:
        return list(self.__rolls)

    @current_rolls.setter
    def current_rolls(self, current_rolls: list[int]):
        self.__rolls = list(current_rolls)

    @property
    def dice(self) -> list[int]:
        return list(self.__dice_sides)

    @dice.setter
    def dice(self, dice_sides: list[int]):
        if (
            not isinstance(dice_sides, list)
            or len(dice_sides) < 1
            or not all(
                isinstance(side, int) and not isinstance(side, bool)
                for side in dice_sides
            )
        ):
            raise ValueError("list of max die integers are expected")
        self.__dice_sides = list(dice_sides)
        self.__rolls = [0 for _ in range(len(self.__dice_sides))]

    @property
    def cap(self) -> int | None:
        return self.__roll_cap

    @cap.setter
    def cap(self, roll_cap: int | None):
        if roll_cap is not None and (
            not isinstance(roll_cap, int) or isinstance(roll_cap, bool) or roll_cap < 0
        ):
            raise ValueError("integer cap is expected")
        self.__roll_cap = roll_cap

    @property
    def bonuses(self) -> list[BonusRule]:
        return list(self.__bonuses)

    @property
    def special(self) -> str | None:
        return self.__special

    @special.setter
    def special(self, special: str | None):
        if special is not None and (not isinstance(special, str)):
            raise ValueError("string special is expected")
        self.__special = special

    @property
    def effect(self) -> str | None:
        return self.__effect

    @effect.setter
    def effect(self, effect: str | None):
        if effect is not None and (not isinstance(effect, str)):
            raise ValueError("string effect is expected")
        self.__effect = effect

    def roll_dice(self) -> list[int]:
        self.__rolls = [
            random.randint(0, min(d, self.cap) if self.cap is not None else d)
            for d in self.dice
        ]
        return list(self.__rolls)

    def bonus_check(
        self, rolls: list[int], current_total: int = 0
    ) -> tuple[int, list[str]]:
        if not rolls:
            return 0, []

        total = current_total
        triggered: list[str] = []

        for bonus in self.bonuses:
            cond_names = (
                ", ".join(getattr(c, "name", str(c)) for c in bonus.conditions) or "any"
            )
            if bonus.match_kind == "per-die":
                if not bonus.conditions:
                    continue

                rule_matches = 0
                for roll in rolls:
                    if any(cond.check(roll) for cond in bonus.conditions):
                        rule_matches += 1

                if rule_matches > 0:
                    before_trigger_total = total
                    exp = rule_matches if bonus.stack_groups else 1
                    total = total * (bonus.multiplier**exp) + (bonus.flat_bonus * exp)
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier}**{exp} + {bonus.flat_bonus}*{exp})"
                    )

            elif bonus.match_kind == "duplicates":
                counts = Counter(rolls)
                groups = 0
                min_group_size = getattr(bonus, "min_group_size", 2)

                for value, count in counts.items():
                    condition_check = (
                        True
                        if not bonus.conditions
                        else any(cond.check(value) for cond in bonus.conditions)
                    )

                    if count >= min_group_size and condition_check:
                        groups += 1

                if groups > 0:
                    before_trigger_total = total
                    exp = groups if bonus.stack_groups else 1
                    total = total * (bonus.multiplier**exp) + (bonus.flat_bonus * exp)
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier}**{exp} + {bonus.flat_bonus}*{exp})"
                    )

                elif bonus.match_kind == "all-match":
                    same_value = (
                        len(rolls) >= bonus.min_group_size and len(set(rolls)) == 1
                    )
                    cond_ok = (
                        True
                        if not bonus.conditions
                        else all(
                            any(cond.check(r) for cond in bonus.conditions)
                            for r in rolls
                        )
                    )

                    if same_value and cond_ok:
                        before_trigger_total = total
                        total = total * bonus.multiplier + bonus.flat_bonus
                        triggered.append(
                            f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                            f"({before_trigger_total} x {bonus.multiplier}**{exp} + {bonus.flat_bonus}*{exp})"
                        )

            elif bonus.match_kind == "all-unique":
                all_unique = len(rolls) > 1 and len(set(rolls)) == len(rolls)

                cond_ok = (
                    True
                    if not bonus.conditions
                    else all(
                        any(cond.check(r) for cond in bonus.conditions) for r in rolls
                    )
                )

                if all_unique and cond_ok:
                    before_trigger_total = total
                    total = total * bonus.multiplier + bonus.flat_bonus
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier} + {bonus.flat_bonus})"
                    )

            elif bonus.match_kind == "extreme-high":
                high_roll = max(rolls)
                cond_ok = (
                    True
                    if not bonus.conditions
                    else any(cond.check(high_roll) for cond in bonus.conditions)
                )
                if cond_ok:
                    before_trigger_total = total
                    total = total * bonus.multiplier + bonus.flat_bonus
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier} + {bonus.flat_bonus})"
                    )

            elif bonus.match_kind == "extreme-low":
                low_roll = min(rolls)
                cond_ok = (
                    True
                    if not bonus.conditions
                    else any(cond.check(low_roll) for cond in bonus.conditions)
                )
                if cond_ok:
                    before_trigger_total = total
                    total = total * bonus.multiplier + bonus.flat_bonus
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier} + {bonus.flat_bonus})"
                    )

            elif bonus.match_kind == "straight":
                straight_length = getattr(bonus, "length", 5)
                unique_sorted_rolls = sorted(set(rolls))

                consecutive = 1
                matched = False

                for i in range(1, len(unique_sorted_rolls)):
                    if unique_sorted_rolls[i] == unique_sorted_rolls[i - 1] + 1:
                        consecutive += 1
                    else:
                        consecutive = 1

                    if consecutive >= straight_length:

                        straight_slice = unique_sorted_rolls[
                            i - straight_length + 1 : i + 1
                        ]

                        cond_ok = (
                            True
                            if not bonus.conditions
                            else all(
                                all(cond.check(r) for r in straight_slice)
                                for cond in bonus.conditions
                            )
                        )

                        if cond_ok:
                            matched = True
                            break

                if matched:
                    before_trigger_total = total
                    total = total * bonus.multiplier + bonus.flat_bonus
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier}**{exp} + {bonus.flat_bonus}*{exp})"
                    )

            elif bonus.match_kind == "last-stand":
                if self.__durability != 0:
                    continue

                cond_ok = (
                    True
                    if not bonus.conditions
                    else any(
                        any(cond.check(r) for cond in bonus.conditions) for r in rolls
                    )
                )

                if cond_ok:
                    before_trigger_total = total
                    exp = groups if bonus.stack_groups else 1
                    total = total * (bonus.multiplier**exp) + (bonus.flat_bonus * exp)
                    triggered.append(
                        f"{bonus.name} ({bonus.match_kind}) [{cond_names}] "
                        f"({before_trigger_total} x {bonus.multiplier}**{exp} + {bonus.flat_bonus}*{exp})"
                    )

        return total, triggered

    def roll_points(self, rolls: list[int] | None = None) -> int:
        if rolls is None:
            rolls = self.roll_dice()
        else:
            self.__rolls = list(rolls)

        total, self.last_triggered_bonuses = self.bonus_check(rolls, sum(rolls))
        self.points = max(0, round(total))
        return self.__points

    def __str__(self) -> str:
        bonus_list = []

        bonus: BonusRule
        for bonus in self.bonuses:
            for extra in bonus.conditions:
                bonus_list.append(extra.name)

        return f"""{self.rarity.capitalize()} {self.name}\nDurability: {self.durability}\nAttribute: {self.attribute}\nDice: {self.dice}\nBonus Conditions: {bonus_list} """
