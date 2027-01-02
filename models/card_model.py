from collections import Counter
import random
from dataclasses import dataclass
from typing import Callable, Literal
from abilities.bonus_rules import BonusRule, DieCondition, evaluate_bonuses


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

    def roll_points(self, rolls: list[int] | None = None) -> int:
        if rolls is None:
            rolls = self.roll_dice()
        else:
            self.__rolls = list(rolls)

        card_stats: dict = {
            "name": self.name,
            "attack": self.points,
            "durability": self.durability,
            "attribute": self.attribute
        }

        total, self.last_triggered_bonuses = evaluate_bonuses(
            card=card_stats, rolls=rolls, bonuses=self.bonuses
        )
        self.points = max(0, round(total))
        return self.__points

    def __str__(self) -> str:
        bonus_list = []

        bonus: BonusRule
        for bonus in self.bonuses:
            for extra in bonus.conditions:
                bonus_list.append(extra.name)

        return f"""{self.rarity.capitalize()} {self.name}\nDurability: {self.durability}\nAttribute: {self.attribute}\nDice: {self.dice}\nBonus Conditions: {bonus_list} """
