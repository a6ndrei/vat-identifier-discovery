
import re


WEIGHTS = [8, 7, 6, 5, 4, 3, 2]


def is_valid_format(raw: str) -> bool:

    return bool(re.fullmatch(r"(GB)?\d{9}(\d{3})?", raw.replace(" ", "").upper().removeprefix("GB")))


def checksum_valid(nine_digits: str) -> bool:
    if not re.fullmatch(r"\d{9}", nine_digits):
        return False
    digits = [int(d) for d in nine_digits]
    total = sum(w * d for w, d in zip(WEIGHTS, digits[:7]))
    total += digits[7] * 10 + digits[8]
    return total % 97 == 0 or (total + 55) % 97 == 0


def normalise(raw: str):

    if raw is None:
        return None, "empty"
    s = raw.strip().strip('"').replace("\t", " ").strip()
    if s == "" or s.upper() in ("NULL", "N/A", "NA"):
        return None, "empty"

    m_prefix = re.match(r"^([A-Z]{2})\s*[\d ]+$", s.upper())
    if m_prefix and m_prefix.group(1) != "GB":
        return None, f"non-UK prefix ({m_prefix.group(1)})"

    digits_only = re.sub(r"[^0-9]", "", s)
    if len(digits_only) == 9:
        return digits_only, "clean-9"
    if len(digits_only) == 12:
        return digits_only[:9], "12-digit-group-branch"
    return None, f"unusable-length-{len(digits_only)}"


if __name__ == "__main__":
    tests = ["GB100177077", "GB 618 1841 40", "GB7914 524 15", "LU 26888617", "", "888800181"]
    for t in tests:
        vat9, note = normalise(t)
        ok = checksum_valid(vat9) if vat9 else None
        print(f"{t!r:25s} -> vat9={vat9}, note={note}, checksum_valid={ok}")
