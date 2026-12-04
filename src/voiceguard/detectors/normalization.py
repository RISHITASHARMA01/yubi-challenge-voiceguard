import re
import unicodedata


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf"
    )

    text = text.translate(str.maketrans({"’": "'", "‘": "'", "–": "-", "—": "-"}))
    text = text.casefold()

    text = re.sub(r"\s+", " ", text)

    return text.strip()
