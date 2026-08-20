
import os
import pandas as pd
from checksum import clean_vat_string, validate_uk_vat


def compute_central_metrics():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    candidates_path = os.path.join(project_root, "data", "candidates.csv")
    spend_pool_path = os.path.join(project_root, "data", "spend_pool.csv")


    try:
        cand_df = pd.read_csv(candidates_path, dtype=str)
    except FileNotFoundError:
        print(f"[!] Nu s-a gasit {candidates_path}. Ruleaza intai src/extract.py!")
        return

    total_sample = len(cand_df)
    found_in_sample = len(cand_df[cand_df["found_in_source"].astype(str).str.lower() == "true"])
    checksum_ok_in_sample = len(cand_df[
                                    (cand_df["found_in_source"].astype(str).str.lower() == "true") &
                                    (cand_df["checksum_ok"].astype(str).str.lower() == "true")
                                    ])


    print("      CIFRA CENTRALA A ZILEI (SAMPLE COVERAGE)    ")
    print("==================================================")
    print(f"Total companii in sample random        : {total_sample}")
    print(f"Gasite in Transparency Spend Data      : {found_in_sample} ({(found_in_sample / total_sample) * 100:.2f}%)")
    print(f"Cu Checksum Valid (Mod-97/9755)        : {checksum_ok_in_sample}")



    try:
        pool_df = pd.read_csv(spend_pool_path, dtype=str)
    except FileNotFoundError:
        print(f"[!] Nu s-a gasit {spend_pool_path}.")
        return

    pool_df["vat_clean"] = pool_df["vat_raw"].apply(clean_vat_string)
    pool_df["is_valid_checksum"] = pool_df["vat_clean"].apply(validate_uk_vat)


    valid_pool = pool_df[pool_df["is_valid_checksum"] == True].copy()

    total_raw_records = len(pool_df)
    total_valid_records = len(valid_pool)
    unique_suppliers_with_valid_vat = valid_pool["supplier_raw"].nunique()
    unique_valid_vat_numbers = valid_pool["vat_clean"].nunique()


    print("   CALCUL INVERS: POTENTIALUL SURSEI LA SCARA    ")

    print(f"Total tranzactii brute in spend pool   : {total_raw_records:,}")
    print(
        f"Tranzactii cu Checksum Valid           : {total_valid_records:,} ({(total_valid_records / total_raw_records) * 100:.2f}%)")
    print(f"Furnizori unici cu VAT valid identificati: {unique_suppliers_with_valid_vat:,}")
    print(f"Numere unice de VAT valide in pool     : {unique_valid_vat_numbers:,}")



if __name__ == "__main__":
    compute_central_metrics()