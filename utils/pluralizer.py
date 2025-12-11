def pluralize(word: str) -> str:
    exceptions = {
        "person": "people", "man": "men", "woman": "women", "child": "children",
        "tooth": "teeth", "foot": "feet", "mouse": "mice", "goose": "geese",
        "status": "statuses", "species": "species", "series": "series",
        "deer": "deer", "fish": "fish", "sheep": "sheep",
    }
    word = word.lower().strip()
    if word in exceptions:
        return exceptions[word]
    if word.endswith("y") and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es"
    if word.endswith("f"):
        return word[:-1] + "ves"
    if word.endswith("fe"):
        return word[:-2] + "ves"
    return word + "s"


def singularize(word: str) -> str:
    word = word.lower().strip()
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("ves"):
        return word[:-3] + "f"
    if word.endswith("ses"):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word