
import os
import re
import pandas as pd
from rapidfuzz import fuzz
from checksum import clean_vat_string, validate_uk_vat


def normalize_company_name(name: str) -> str:

    if not isinstance(name, str):
        return ""

    name = name.upper()

    legal_suffixes = r'\b(LIMITED|LTD|PLC|LLP|PUBLIC LIMITED COMPANY|SERVICES|UK|GROUP|HOLDINGS|CORP|CORPORATION|CO)\b'
    name = re.sub(legal_suffixes, ' ', name)

    name = re.sub(r'[^A-Z0-9]', ' ', name)
    return " ".join(name.split())


def run_extraction(sample_path: str = None,
                   pool_path: str = None,
                   output_path: str = None,
                   threshold: int = 90):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    if sample_path is None:
        sample_path = os.path.join(project_root, "data", "sample.csv")
    if pool_path is None:
        pool_path = os.path.join(project_root, "data", "spend_pool.csv")
    if output_path is None:
        output_path = os.path.join(project_root, "data", "candidates.csv")

    if not os.path.exists(sample_path):
        print(f" Fisierul de sample lipseste: {sample_path}")
        return

    if not os.path.exists(pool_path):
        print(f" Fisierul de pool lipseste: {pool_path}")
        return


    sample_df = pd.read_csv(sample_path, dtype=str)
    pool_df = pd.read_csv(pool_path, dtype=str)


    print(" Normalizare denumiri companii si furnizori...")
    sample_df["norm_name"] = sample_df["CompanyName"].apply(normalize_company_name)
    pool_df["norm_supplier"] = pool_df["supplier_raw"].apply(normalize_company_name)


    unique_pool = pool_df.drop_duplicates(subset=["norm_supplier", "vat_raw"]).dropna(subset=["norm_supplier"])
    pool_records = unique_pool[["supplier_raw", "norm_supplier", "vat_raw", "source_file"]].to_dict("records")

    candidates = []
    print(f" Rulam cautarea fuzzy (prag >= {threshold}) pentru {len(sample_df)} companii...")

    found_in_sample = 0

    for _, s_row in sample_df.iterrows():
        c_num = s_row.get("CompanyNumber", "")
        c_name = s_row.get("CompanyName", "")
        norm_c_name = s_row["norm_name"]

        best_match = None
        highest_score = 0


        if not norm_c_name:
            continue

        for p_row in pool_records:
            score = fuzz.token_sort_ratio(norm_c_name, p_row["norm_supplier"])
            if score >= threshold and score > highest_score:
                highest_score = score
                best_match = p_row

        if best_match:
            found_in_sample += 1
            vat_raw = best_match["vat_raw"]
            vat_clean = clean_vat_string(vat_raw)
            chk_ok = validate_uk_vat(vat_clean)

            candidates.append({
                "CompanyNumber": c_num,
                "CompanyName": c_name,
                "found_in_source": "True",
                "source_supplier": best_match["supplier_raw"],
                "match_score": highest_score,
                "source_file": best_match["source_file"],
                "vat_brut": vat_raw,
                "vat_curat": vat_clean,
                "checksum_ok": str(chk_ok)
            })
        else:
            candidates.append({
                "CompanyNumber": c_num,
                "CompanyName": c_name,
                "found_in_source": "False",
                "source_supplier": "",
                "match_score": 0,
                "source_file": "",
                "vat_brut": "",
                "vat_curat": "",
                "checksum_ok": "False"
            })

    cand_df = pd.DataFrame(candidates)
    cand_df.to_csv(output_path, index=False)

    total_chk_ok = len(cand_df[(cand_df["found_in_source"] == "True") & (cand_df["checksum_ok"] == "True")])

    print("\n REZULTATE EXTRACTIE SAMPLE ")
    print(f"Total companii evaluate          : {len(sample_df)}")
    print(f"Companii gasite in Spend Pool    : {found_in_sample} ({(found_in_sample / len(sample_df)) * 100:.2f}%)")
    print(f"Candidati cu Checksum Valid (OK) : {total_chk_ok}")
    print(f" Fisier salvat: {output_path}")


    pool_df["vat_clean"] = pool_df["vat_raw"].apply(clean_vat_string)
    pool_df["chk_valid"] = pool_df["vat_clean"].apply(validate_uk_vat)
    valid_pool = pool_df[pool_df["chk_valid"] == True]
    unique_suppliers = valid_pool["supplier_raw"].nunique()
    print(f"\n POTENTIAL GENERAL POOL ")
    print(f"Total furnizori unici cu VAT valid in tot pool-ul: {unique_suppliers:,}")


if __name__ == "__main__":
    run_extraction()