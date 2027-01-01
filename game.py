import random

from read_json import deck_from_json

deck_choice = input("Get Cards from these decks - [Main Deck, Santa Deck]: ")

try:
    deck_name, bunch_of_cards = deck_from_json("main.json")
except:
    print("NO")
    exit()

print(f"{deck_name} Cards:\n")
for card in bunch_of_cards:
    print(card, "\n")

for _ in range(10):
    user_card = random.choice(bunch_of_cards)

    print(f"\nUser picked the {user_card.name}!")

    roll = user_card.roll_points()
    
    print(f"\n{user_card.current_rolls} -> {roll}")
