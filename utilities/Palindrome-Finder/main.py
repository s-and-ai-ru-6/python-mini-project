"""Find words that read the same after lowercase normalization."""


def is_palindrome(word: str) -> bool:
    """Return whether a word equals its lowercase reversal.

    The empty string is a palindrome because it equals its own reversal.
    """
    normalized = word.lower()
    return normalized == normalized[::-1]


def find_palindromes(words):
    """Return palindromic words in their original order and spelling.

    ``words`` must be an iterable of strings. Matching is case-insensitive,
    while returned values preserve the source spelling and order.
    """
    return [word for word in words if is_palindrome(word)]


def main() -> None:
    """Read a line of words and print those that are palindromes."""
    words = input("Enter words separated by spaces: ").split()
    matches = find_palindromes(words)
    print(", ".join(matches) if matches else "No palindromes found.")


if __name__ == "__main__":
    main()
