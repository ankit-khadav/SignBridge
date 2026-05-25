# Verify gloss mapping on a few realistic sentences
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from phase2.nlp.gloss_mapper import GlossMapper


def show(text):
    mapper = GlossMapper()
    tokens = mapper.to_gloss(text)
    print(f"INPUT  : {text!r}")
    print(f"TOKENS : {tokens}")
    print(f"COUNT  : {len(tokens)}")
    skipped = mapper.last_skipped()
    if skipped:
        print(f"SKIPPED: {skipped}")
    print()


def main():
    show("Hello, my name is Ankit.")
    show("OK 123")                          # numbers should be skipped
    show("  multiple   spaces  here  ")     # whitespace normalization
    show("It's a test!")                    # apostrophe handling
    show("Sign language is beautiful.")     # general test


if __name__ == "__main__":
    main()