"""
beautify.py - Turn the half-width punctuation into full-width punctuation
"""

import re
import sys

HALFWIDTH_TO_FULLWIDTH = {
    ",": "，",
    ".": "。",
    "!": "！",
    "?": "？",
    ":": "：",
}


URL = r"https?://[!-~]*[A-Za-z0-9/]"
THOUSANDS_SEPARATOR = r"(?<=\d),(?=\d{3}(?!\d))"
# Dots and colons inside an ASCII token, e.g. 3.14, 12:30, Node.js, .env
TOKEN_PUNCTUATION = r"(?:(?<=[A-Za-z0-9/\s])|^)[.:]+(?=[A-Za-z0-9/\\])"
PUNCTUATION = re.compile(
    rf"({URL}|{THOUSANDS_SEPARATOR}|{TOKEN_PUNCTUATION})|[,.!?:]+"
)
SENTENCE_END = re.compile(r"(?<=[.!?])(?=\s)|(?<=[。！？\n])")
CJK = re.compile(r"[\u3400-\u9fff]")


def convert_to_fullwidth(text: str) -> str:
    """Convert half-width punctuation to full-width in Chinese text.

    English sentences of two or more words keep their punctuation.
    """
    if not CJK.search(text):
        return text

    def widen(match: re.Match) -> str:
        if match[1]:
            return match[0]
        return "".join(HALFWIDTH_TO_FULLWIDTH[char] for char in match[0])

    return "".join(
        PUNCTUATION.sub(widen, sentence)
        if CJK.search(sentence) or len(sentence.split()) == 1
        else sentence
        for sentence in SENTENCE_END.split(text)
    )


def beautify_file(input_path: str, output_path: str | None = None) -> str:
    """Read the file, convert the punctuation, and write back or output to a new file

    Args:
        input_path: Input file path
        output_path: Output file path, if None, the original file will be overwritten

    Returns:
        The converted text
    """
    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    converted = convert_to_fullwidth(text)

    dest = output_path if output_path else input_path
    with open(dest, "w", encoding="utf-8") as f:
        f.write(converted)

    return converted


def main():
    from main import copy_text

    if len(sys.argv) < 2:
        print("Usage: python beautify.py <input file> [output file]")
        print("  If no output file is specified, the original file will be overwritten.")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    result = beautify_file(input_path, output_path)

    dest = output_path if output_path else input_path
    print(f"Done, the result is written to: {dest}")
    copy_text(result)


if __name__ == "__main__":
    main()