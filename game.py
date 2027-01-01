import random
import sys

from models.player_model import Player
from read_json import deck_from_json

DECK_FILES = {
    "main": "main.json",
    "chaos": "chaos.json",
}

players = [
    Player("Player1"),
    Player("Player2"),
    Player("Player3"),
    Player("Player4"),
]

deck_choice = (
    input("Get Cards from these decks - [Main Deck, Chaos Deck]: ").strip().lower()
)
deck_path = DECK_FILES.get(deck_choice)

try:
    deck_name, bunch_of_cards = deck_from_json(deck_path)
except Exception as exc:
    print(f"Failed to load deck '{deck_path}': {exc}")
    sys.exit(1)

if not bunch_of_cards:
    print(f"{deck_name} has no cards.")
    sys.exit(1)


for turn in range(10):
    player = players[turn % len(players)]
    user_card = random.choice(bunch_of_cards)

    print(f"\n{player.name} picked the {user_card.name}!")
    print(f"\n{user_card}")

    roll = user_card.roll_points()

    if len(user_card.last_triggered_bonuses) > 0:
        print(
            f"Roll: {user_card.current_rolls} -> "
            f"[{' -> '.join(user_card.last_triggered_bonuses) or 'no bonus'}] -> {roll}"
        )
    else:
        print(f"Roll: {user_card.current_rolls} -> {roll}")

    print("\n")

    if user_card.last_triggered_bonuses:
        print("Bonuses triggered:")
        for b in user_card.last_triggered_bonuses:
            print(f"  - {b}")
    else:
        print("Bonuses triggered: none")
