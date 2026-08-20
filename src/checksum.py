
import re
import pandas as pd


def clean_vat_string(vat_raw: str) -> str:

    if not isinstance(vat_raw, str):
        return ""
    clean = vat_raw.upper().replace("GB", "").strip()
    digits_only = "".join(filter(str.isdigit, clean))


    if len(digits_only) == 12 and digits_only.endswith("000"):
        digits_only = digits_only[:9]

    return digits_only


def validate_uk_vat(vat_raw: str) -> bool:

    clean_vat = clean_vat_string(vat_raw)
    if len(clean_vat) != 9:
        return False

    if int(clean_vat) == 0:
        return False

    digits = [int(d) for d in clean_vat]
    weights = [8, 7, 6, 5, 4, 3, 2]

    weighted_sum = sum(d * w for d, w in zip(digits[:7], weights))
    check_digits = digits[7] * 10 + digits[8]


    if (weighted_sum + check_digits) % 97 == 0:
        return True


    if (weighted_sum + 55 + check_digits) % 97 == 0:
        return True

    return False


def test_checksum_unit():

    known_cases = {
        "GB 220 4302 31": (True, "Tesco Stores Ltd - Classic Mod-97"),
        "GB 245 7193 48": (True, "BT Group (British Telecom) - Classic Mod-97"),
        "GB 999999973": (True, "HMRC Test Number - Classic Mod-97"),
        "GB 999999918": (True, "Rule 9755 Test Case (passes new-style only)"),
        "123456789": (False, "Random invalid sequence"),
        "000000000": (False, "Dummy zero sequence"),
        "GB12345": (False, "Prea scurt"),
        "N/A": (False, "Placeholder text")
    }

    print("=== TESTE DE CONTROL CHECKSUM ===")
    all_passed = True
    for val, (expected, desc) in known_cases.items():
        res = validate_uk_vat(val)
        status = "PASS" if res == expected else "FAIL"
        if res != expected:
            all_passed = False
        print(f"[{status}] Input: {val:<18} | Rezultat: {res:<5} | Asteptat: {expected:<5} ({desc})")
    return all_passed


def evaluate_pool_checksum(pool_path: str = "data/spend_pool.csv"):

    try:
        df = pd.read_csv(pool_path, dtype=str)
    except FileNotFoundError:
        print(f" Fisierul {pool_path} nu a fost gasit.")
        return

    total_rows = len(df)
    if total_rows == 0:
        print(" Pool-ul este gol.")
        return

    df["vat_clean"] = df["vat_raw"].apply(clean_vat_string)
    df["checksum_valid"] = df["vat_raw"].apply(validate_uk_vat)

    valid_count = df["checksum_valid"].sum()
    valid_pct = (valid_count / total_rows) * 100


    nine_digits_failed = df[
        (df["vat_clean"].str.len() == 9) &
        (~df["checksum_valid"])
        ]

    print("\n EVALUARE CHECKSUM PE SPEND POOL ")
    print(f"Total inregistrari in pool : {total_rows:,}")
    print(f"Inregistrari checksum valide: {valid_count:,} ({valid_pct:.2f}%)")
    print(f"Inregistrari invalide / drop: {total_rows - valid_count:,} ({100 - valid_pct:.2f}%)")
    print(f"Siruri de 9 cifre care au picat checksum: {len(nine_digits_failed):,}")


if __name__ == "__main__":
    test_checksum_unit()
    evaluate_pool_checksum()