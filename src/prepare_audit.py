
import os
import pandas as pd
from checksum import clean_vat_string, validate_uk_vat

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
pool_path = os.path.join(project_root, "data", "spend_pool.csv")
audit_path = os.path.join(project_root, "data", "audit.csv")

pool_df = pd.read_csv(pool_path, dtype=str)
pool_df["vat_clean"] = pool_df["vat_raw"].apply(clean_vat_string)
pool_df["chk_valid"] = pool_df["vat_clean"].apply(validate_uk_vat)


valid_entries = pool_df[pool_df["chk_valid"] == True].drop_duplicates(subset=["vat_clean"]).head(12)

audit_df = pd.DataFrame({
    "vat_number": valid_entries["vat_clean"],
    "expected_supplier_name": valid_entries["supplier_raw"],
    "source_file": valid_entries["source_file"],
    "checked_at": "",
    "hmrc_valid": "",
    "hmrc_returned_name": "",
    "hmrc_returned_postcode": "",
    "verdict": "",
    "notes": ""
})

audit_df.to_csv(audit_path, index=False)
