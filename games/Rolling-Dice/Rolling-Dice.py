import random

DICE_EMOJI = {
    1: '⚀',
    2: '⚁',
    3: '⚂',
    4: '⚃',
    5: '⚄',
    6: '⚅',
}


def format_roll_summary(first_die: int, second_die: int) -> str:
    """Format the emoji-annotated dice values and their total for display."""
    total = first_die + second_die
    return (
        f"Dice 1: {first_die} {DICE_EMOJI[first_die]}\n"
        f"Dice 2: {second_die} {DICE_EMOJI[second_die]}\n"
        f"📊 Total: {total}\n"
    )


def main():
    global choice, dice_emoji, num1, num2
    print("🎲 Dice Rolling Game! 🎲")
    print("Roll two dice and see what you get!\n")

    dice_emoji = DICE_EMOJI

    while True:
        choice = input("🎲 Roll the dice? (y/n): ").lower()

        if choice == "y":
            num1 = random.randint(1, 6)
            num2 = random.randint(1, 6)
            print("\n🎲 Rolling...")
            print(format_roll_summary(num1, num2))

        elif choice == "n":
            print("\n👋 Thanks for playing! See you next time!\n")
            break

        else:
            print("❌ Invalid input!! Please enter 'y' or 'n'.\n")


if __name__ == '__main__':
    main()
