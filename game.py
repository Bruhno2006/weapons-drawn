import random

from read_json import deck_from_json

deck_choice = input("Get Cards from these decks - [Main Deck, Santa Deck]: ")

if deck_choice.lower() == "main deck":
    deck_name, bunch_of_cards = deck_from_json("main_deck.json")
else:
    print("NO")
    exit()

print(f"{deck_name} Cards:\n")
for card in bunch_of_cards:
    print(card, "\n")

for _ in range(10):
    user_card = random.choice(bunch_of_cards)

    print(f"\nUser picked the {user_card.name}!")

# for _ in range(10):
#     print(user_card.roll_points())
