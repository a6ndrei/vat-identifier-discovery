
import os
import re
import pandas as pd
from rapidfuzz import fuzz


def clean_postcode(pc: str) -> str:

    if not isinstance(pc, str) or pd.isna(pc):
        return ""
    return re.sub(r'[^A-Z0-9]', '', pc.upper())


def normalize_text(text: str) -> str:

    if not isinstance(text, str) or pd.isna(text):
        return ""
    text = text.upper()
    legal_suffixes = r'\b(LIMITED|LTD|PLC|LLP|PUBLIC LIMITED COMPANY|SERVICES|UK|GROUP|HOLDINGS|CO)\b'
    text = re.sub(legal_suffixes, ' ', text)
    text = re.sub(r'[^A-Z0-9]', ' ', text)
    return " ".join(text.split())


def evaluate_record(row: dict) -> tuple[str, str, int, bool]:


    is_valid = str(row.get("hmrc_valid", "")).strip().lower() in ["true", "1", "valid"]
    if not is_valid:
        return "REJECT", "HMRC_RETURNED_INVALID_OR_NOT_FOUND", 0, False

    expected_name = str(row.get("expected_supplier_name", ""))
    hmrc_name = str(row.get("hmrc_returned_name", ""))


    norm_expected = normalize_text(expected_name)
    norm_hmrc = normalize_text(hmrc_name)

    name_score = int(fuzz.token_sort_ratio(norm_expected, norm_hmrc))


    expected_pc = clean_postcode(str(row.get("expected_postcode", "")))
    hmrc_pc = clean_postcode(str(row.get("hmrc_returned_postcode", "")))

    postcode_match = bool(expected_pc and hmrc_pc and (expected_pc == hmrc_pc))


    if name_score >= 95:
        verdict = "MATCH"
        reason = "PERFECT_OR_NEAR_PERFECT_NAME_MATCH"
    elif name_score >= 80 and postcode_match:
        verdict = "MATCH"
        reason = "STRONG_NAME_AND_POSTCODE_MATCH"
    elif name_score >= 70:
        if postcode_match:
            verdict = "MATCH"
            reason = "MODERATE_NAME_WITH_POSTCODE_CONFIRMATION"
        else:
            verdict = "REVIEW"
            reason = "NAME_SIMILAR_BUT_ADDRESS_DIFFERS_OR_MISSING"
    elif postcode_match:
        verdict = "REVIEW"
        reason = "POSTCODE_MATCH_BUT_DIFFERENT_TRADING_NAME"
    else:
        verdict = "REJECT"
        reason = "NAME_MISMATCH_BELOW_THRESHOLD"

    return verdict, reason, name_score, postcode_match


def run_matching():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    input_path = os.path.join(project_root, "data", "audit.csv")
    output_path = os.path.join(project_root, "data", "matches.csv")

    if not os.path.exists(input_path):
        print(f" Fisierul {input_path} nu exista.")
        return

    df = pd.read_csv(input_path, dtype=str)
    print(f" Se evalueaza {len(df)} inregistrari din {input_path}...")

    results = []
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        verdict, reason, name_score, pc_match = evaluate_record(row_dict)

        results.append({
            "vat_number": row_dict.get("vat_number", ""),
            "expected_name": row_dict.get("expected_supplier_name", ""),
            "hmrc_name": row_dict.get("hmrc_returned_name", ""),
            "hmrc_postcode": row_dict.get("hmrc_returned_postcode", ""),
            "name_similarity_score": name_score,
            "postcode_matched": pc_match,
            "verdict": verdict,
            "decision_reason": reason
        })

    out_df = pd.DataFrame(results)
    out_df.to_csv(output_path, index=False)

    print(f" Rezultate salvate cu succes in {output_path}\n")
    print(" SUMAR VERDICTE AUTOMATE")
    print(out_df["verdict"].value_counts())
    print("-" * 35)
    for _, r in out_df.iterrows():
        print(
            f"[{r['verdict']:<6}] Scor: {r['name_similarity_score']:<3} | Expected: {r['expected_name'][:25]:<25} | HMRC: {str(r['hmrc_name'])[:25]:<25} | Motiv: {r['decision_reason']}")


if __name__ == "__main__":
    run_matching()