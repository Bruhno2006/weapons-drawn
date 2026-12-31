# from collections import Counter
# from collections.abc import Callable
# from dataclasses import dataclass, field
# import random
# from typing import Literal


# @dataclass(frozen=True)
# class BonusRule:
#     condition: Callable[[int], bool] | None = None
#     match_kind: Literal["per-die", "duplicates", "effect"] = "per-die"
#     min_group_size: int = 2
#     multiplier: int = 1
#     flat_bonus: int = 0
#     stack_groups: bool = True
#     effect: str = None


# @dataclass
# class Card:
#     name: str
#     rarity: str
#     dice_sides: list[int]
#     durability: int
#     attribute: str
#     points: int = 0
#     bonuses: list[BonusRule] = field(default_factory=list)

#     def roll_dice(self) -> list[int]:
#         return [random.randint(1, sides) for sides in self.dice_sides]

#     @staticmethod
#     def duplicate_counts(rolls: list[int]) -> dict[int, int]:
#         counts = Counter(rolls)
#         return {value: count for value, count in counts.items() if count > 1}

#     @staticmethod
#     def has_duplicates(rolls: list[int]) -> bool:
#         return len(rolls) != len(set(rolls))

#     def resolve_roll(self, rolls: list[int] | None = None):
#         if rolls is None:
#             rolls = self.roll_dice()

#         total = sum(rolls)
#         dups = self.duplicate_counts(rolls)

#         for bonus in self.bonuses:
#             if "per-die" in bonus.match_kind:
#                 if bonus.condition is None:
#                     continue
#                 for roll in rolls:
#                     if bonus.condition(roll):
#                         total = total * bonus.multiplier + bonus.flat_bonus

#             if "duplicates" in bonus.match_kind:
#                 matching_groups = [
#                     (value, count)
#                     for value, count in dups.items()
#                     if count >= bonus.min_group_size
#                 ]
#                 if not matching_groups:
#                     continue
#                 groups_to_apply = (
#                     matching_groups if bonus.stack_groups else matching_groups[:1]
#                 )
#                 for _value, _count in groups_to_apply:
#                     total = total * bonus.multiplier + bonus.flat_bonus

#             if "effect" in bonus.match_kind:
#                 if bonus.condition is None:
#                     continue
#                 for roll in rolls:
#                     if bonus.condition(roll):
#                         if bonus.effect is None:
#                             continue
#                         elif bonus.effect.upper() == "FREEZE":
#                             print("Player is now frozen")
#                         elif bonus.effect.upper() == "BURN":
#                             print("Player is now burning")
#                         elif bonus.effect.upper() == "CRITICAL":
#                             print("Player is now in critical danger!")

#         self.points += total


# card1 = Card(
#     name="Bruno",
#     rarity="Common",
#     dice_sides=[1, 2, 3, 4, 5],
#     durability=3,
#     attribute="ATTACK",
#     points=20,
#     bonuses=[
#         BonusRule(
#             match_kind=["per-die", "duplicates"],
#             condition=lambda a: a > 10,
#             multiplier=2,
#         )
#     ],
# )

# card2 = Card(
#     name="Bruno",
#     rarity="Common",
#     dice_sides=[1, 2, 3, 4, 5],
#     durability=3,
#     attribute="ATTACK",
#     bonuses=[
#         BonusRule(
#             match_kind=["per-die", "duplicates"],
#             condition=lambda a: a > 10,
#             multiplier=2,
#         )
#     ],
# )

# card3 = Card(
#     name="Bruno",
#     rarity="Common",
#     dice_sides=[1, 2, 3, 4, 5],
#     durability=3,
#     attribute="ATTACK",
#     bonuses=[]
# )

# card1.resolve_roll()
# card2.resolve_roll()
# card3.resolve_roll()

# print([card for card in [card1, card2, card3]])