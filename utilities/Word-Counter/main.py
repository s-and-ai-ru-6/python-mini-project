
import string


def count_words(text: str) -> dict[str, int]:
    """Count case-normalized whitespace-delimited words.

    Remove surrounding ASCII punctuation.
    Preserve punctuation inside words.
    Ignore empty tokens after stripping punctuation.
    """
    counts = {}

    for token in text.split():
        word = token.strip(string.punctuation).lower()

        if word:
            counts[word] = counts.get(word, 0) + 1

    return counts


def main():
    print("Word Counter")
    text = input("Enter text: ")
    result = count_words(text)
    print(result)


if __name__ == "__main__":
    main()
