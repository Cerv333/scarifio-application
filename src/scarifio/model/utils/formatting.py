import re


def to_camel_case(name: str) -> str:
    if not name:
        return name

    # Normalize separators to underscore
    s = re.sub(r"[\-\s]+", "_", name.strip())

    # If there are no underscores, assume it's already camel-ish.
    if "_" not in s:
        return s

    parts = [p for p in s.split("_") if p]
    if not parts:
        return ""

    first = parts[0].lower()
    rest = "".join(p[:1].upper() + p[1:] for p in parts[1:])
    return first + rest