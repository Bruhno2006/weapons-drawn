import time
from models.card_model import Card

clearConsole = lambda: print("\n" * 150)


class Player:
    MAX_INVENTORY_SIZE = 7

    def __init__(
        self,
        name: str,
        health: int | float = 300.00,
        attack: int | float = 1.0,
        defence: int | float = 0.0,
        inventory: list[Card] | None = None,
    ):
        self.name = name
        self.health = health
        self.attack = attack
        self.defence = defence
        self.__inventory: list[Card] = list(inventory) if inventory is not None else []

        self.__opponent: Player | None = None

        self.__maxHealth = health
        self.__maxAttack = 0.0
        self.__maxDefence = 0.0

        self.__currentEffect = None
        self.__effectCount = 0

        self.__criticalHit = 8
        self.__criticalMultiplier = 2

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, name: str):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("non-empty string name is expected")
        self.__name = name

    @property
    def health(self) -> int | float:
        return self.__health

    @health.setter
    def health(self, health: int | float):
        if not isinstance(health, (int, float)):
            raise ValueError("integer or float health is expected")
        elif health < 0:
            raise ValueError("health cannot be negative")
        self.__health = health

    @property
    def attack(self) -> int | float:
        return self.__attack

    @attack.setter
    def attack(self, attack: int | float):
        if not isinstance(attack, (int, float)):
            raise ValueError("integer or float attack is expected")
        elif attack < 0:
            raise ValueError("attack cannot be negative")
        self.__attack = attack

    @property
    def defence(self) -> int | float:
        return self.__defence

    @defence.setter
    def defence(self, defence: int | float):
        if not isinstance(defence, (int, float)):
            raise ValueError("integer or float defence is expected")
        elif defence < 0:
            raise ValueError("defence cannot be negative")
        self.__defence = defence

    @property
    def inventory(self) -> list[Card]:
        return self.__inventory

    @inventory.setter
    def inventory(self, new_inv: list[Card]) -> None:
        self.__inventory = list(new_inv)

    @property
    def opponent(self) -> Player:  # type: ignore
        return self.__opponent

    @opponent.setter
    def opponent(self, opponent: Player | None) -> None: # type: ignore
        if opponent is not None and not isinstance(opponent, Player):
            raise ValueError("Player or None is expected")

        if self.__opponent is opponent:
            return

        previous = self.__opponent
        self.__opponent = opponent

        if previous is not None and previous.opponent is self:
            previous.opponent = None

        if opponent is not None and opponent.opponent is not self:
            opponent.opponent = self

    def addCard(self, card: Card) -> bool:
        if len(self.__inventory) < self.MAX_INVENTORY_SIZE:
            print(f"{card.name.title()} is added to {self.name} hand")
            time.sleep(2)
            self.__inventory.append(card)
            return True
        else:
            print("Inventory is full")
            time.sleep(2)
            return False

    def discardCard(self, card) -> bool:
        if card in self.__inventory:
            print(f"{card.name.title()} has been discarded from {self.name} hand")
            time.sleep(2)
            self.__inventory.remove(card)
            return True
        else:
            print(f"{card.name.title()} is not in {self.name} hand")
            time.sleep(2)
            return False

    def selectCard(self) -> Card | None:
        clearConsole()
        if not self.__inventory:
            print("Inventory is empty")
            time.sleep(2)
            return None

        for idx, card in enumerate(self.__inventory, start=1):
            print(f"{idx}: {card}", end=" ")
        print("\n")

        selectedCard = input("Enter card name/position: ").strip().lower()
        if not selectedCard or selectedCard == "":
            return None

        if len(self.inventory) > 0:
            if selectedCard.isdigit() and (
                0 <= int(selectedCard) - 1 <= len(self.inventory) - 1
            ):
                return self.inventory[int(selectedCard) - 1]
            else:
                for card in self.__inventory:
                    if card.name.lower() == selectedCard:
                        return card

            print("Selected card is not in inventory")
            time.sleep(2)
            return None

    def __str__(self) -> str:
        return (
            f"{self.name} Stats:\n"
            f"Health: {self.health}\n"
            f"Strength: {self.attack}\n"
            f"Defence: {self.defence}"
        )
