"""Anagram Finder utility with strict validation and failure-safe I/O."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys
from typing import Iterable

MAX_WORD_LENGTH = 256
MAX_DICTIONARY_SIZE = 100_000


class AnagramFinderError(ValueError):
    """Actionable validation or processing error raised by Anagram Finder."""


def normalize_word(word: str, *, field: str = "word") -> str:
    """Validate and lowercase a single alphabetic word without mutating caller state."""
    if not isinstance(word, str):
        raise TypeError(
            f"Invalid {field}: expected str, got {type(word).__name__}. "
            "Pass string words only."
        )
    cleaned = word.strip()
    if not cleaned:
        raise AnagramFinderError(
            f"Invalid {field}: value cannot be empty or whitespace. "
            "Provide at least one alphabetic letter."
        )
    if len(cleaned) > MAX_WORD_LENGTH:
        raise AnagramFinderError(
            f"Invalid {field} of length {len(cleaned)}: maximum supported length "
            f"is {MAX_WORD_LENGTH} characters."
        )
    if not cleaned.isalpha():
        raise AnagramFinderError(
            f"Invalid {field} {word!r}: only alphabetic characters are supported. "
            "Remove digits, spaces, or punctuation."
        )
    return cleaned.lower()


def letter_signature(word: str) -> Counter[str]:
    """Return the lowercase letter multiplicity Counter for a validated word."""
    return Counter(normalize_word(word))


def find_anagrams(query: str, dictionary: Iterable[str]) -> list[str]:
    """Return dictionary words with identical lowercase-letter multiplicities to `query`.

    Excludes `query` itself (case-insensitive) and preserves dictionary order.
    Validates all inputs before returning so failures never mutate caller data.
    """
    query_norm = normalize_word(query, field="query")
    query_counts = Counter(query_norm)

    if isinstance(dictionary, (str, bytes)):
        raise TypeError(
            "Invalid dictionary: expected an iterable of word strings (e.g. "
            "['silent', 'enlist']), not a single str/bytes."
        )

    try:
        iterator = iter(dictionary)
    except TypeError as exc:
        raise TypeError(
            f"Invalid dictionary: expected an iterable of strings, got "
            f"{type(dictionary).__name__}."
        ) from exc

    validated_entries: list[tuple[str, str]] = []
    for index, entry in enumerate(iterator):
        if len(validated_entries) >= MAX_DICTIONARY_SIZE:
            raise AnagramFinderError(
                f"Dictionary exceeds supported limit of {MAX_DICTIONARY_SIZE} words."
            )
        norm_entry = normalize_word(entry, field=f"dictionary[{index}]")
        validated_entries.append((entry.strip(), norm_entry))

    matches: list[str] = []
    for original, norm_entry in validated_entries:
        if norm_entry == query_norm:
            continue
        if Counter(norm_entry) == query_counts:
            matches.append(original)
    return matches


def load_dictionary_file(dict_path: str | Path) -> list[str]:
    """Read newline- or comma-delimited words from `dict_path` with actionable errors."""
    path = Path(dict_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dictionary file not found: {path}. Check the path and try again."
        )
    if path.is_dir():
        raise IsADirectoryError(
            f"Dictionary path {path} is a directory, expected a UTF-8 text file."
        )
    try:
        raw_text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise AnagramFinderError(
            f"Dictionary file {path} is not valid UTF-8 text. Save it as UTF-8 and retry."
        ) from exc

    words: list[str] = []
    for line in raw_text.splitlines():
        for part in line.split(","):
            token = part.strip()
            if token:
                words.append(token)
    if not words:
        raise AnagramFinderError(
            f"Dictionary file {path} contains no words. Add one word per line or comma-separated."
        )
    return words


def find_anagrams_from_file(
    query: str,
    dict_path: str | Path,
    output_path: str | Path | None = None,
) -> list[str]:
    """Find anagrams from `dict_path`, writing `output_path` only if all checks succeed."""
    words = load_dictionary_file(dict_path)
    matches = find_anagrams(query, words)

    if output_path is not None:
        out = Path(output_path)
        if out.exists() and out.is_dir():
            raise IsADirectoryError(
                f"Output path {out} is a directory. Provide a file path instead."
            )
        if not out.parent.exists():
            raise FileNotFoundError(
                f"Output directory does not exist: {out.parent}. Create it first."
            )
        out.write_text(",".join(matches) + ("\n" if matches else ""), encoding="utf-8")

    return matches


def _parse_words_arg(raw_words: list[str]) -> list[str]:
    parsed: list[str] = []
    for chunk in raw_words:
        for item in chunk.split(","):
            parsed.append(item)
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find anagrams with exact lowercase-letter multiplicities."
    )
    parser.add_argument("-q", "--query", help="Query word to match anagrams against.")
    parser.add_argument(
        "-w",
        "--words",
        nargs="+",
        help="Dictionary words (space- or comma-separated).",
    )
    parser.add_argument(
        "-f",
        "--dict-file",
        help="Path to UTF-8 text file containing dictionary words.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Optional output file path (written only on success).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Anagram Finder. Returns 0 on success, 1 on failure."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    interactive = args.query is None and args.words is None and args.dict_file is None
    try:
        if interactive:
            print("🔤 Anagram Finder 🔤")
            print("Find dictionary words matching a query's exact letter counts.\n")
            query = input("🎯 Enter query word: ")
            raw_line = input("📝 Enter dictionary words (comma-separated): ")
            dictionary: list[str] = [item for item in raw_line.split(",")]
        else:
            if args.query is None:
                raise AnagramFinderError(
                    "Missing --query. Provide a query word with --query <word>."
                )
            if args.words is not None and args.dict_file is not None:
                raise AnagramFinderError(
                    "Provide either --words or --dict-file, not both."
                )
            if args.dict_file is not None:
                matches = find_anagrams_from_file(
                    args.query, args.dict_file, output_path=args.output
                )
                print(",".join(matches))
                return 0
            if args.words is None:
                raise AnagramFinderError(
                    "Missing dictionary input. Pass --words <w1,w2,...> or --dict-file <path>."
                )
            query = args.query
            dictionary = _parse_words_arg(args.words)

        matches = find_anagrams(query, dictionary)
        if args.output is not None:
            out = Path(args.output)
            if out.exists() and out.is_dir():
                raise IsADirectoryError(
                    f"Output path {out} is a directory. Provide a file path instead."
                )
            if not out.parent.exists():
                raise FileNotFoundError(
                    f"Output directory does not exist: {out.parent}. Create it first."
                )
            out.write_text(",".join(matches) + ("\n" if matches else ""), encoding="utf-8")

        if interactive:
            print(f"✅ Matches: {','.join(matches) if matches else '(none)'}")
            print("\n👋 Thanks for using Anagram Finder!")
        else:
            print(",".join(matches))
        return 0
    except (AnagramFinderError, TypeError, OSError) as exc:
        print(f"❌ Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
