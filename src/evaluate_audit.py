import os
import pandas as pd
from rapidfuzz import fuzz

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
audit_path = os.path.join(project_root, "data", "audit.csv")

df = pd.read_csv(audit_path, dtype=str)

total_checked = len(df)
valid_count = len(df[df["hmrc_valid"].str.lower() == "true"])
matches = len(df[df["verdict"].str.upper() == "MATCH"])
mismatches = len(df[df["verdict"].str.upper() == "REJECT"])

precision = (matches / total_checked) * 100 if total_checked > 0 else 0
fp_rate = (mismatches / total_checked) * 100 if total_checked > 0 else 0

print("\n REZULTATE AUDIT MANUAL HMRC")
print(f"Total VAT-uri verificate manual : {total_checked}")
print(f"Active si valide in HMRC        : {valid_count} ({(valid_count/total_checked)*100:.1f}%)")
print(f"Potriviri confirmate (MATCH)    : {matches}")
print(f"Rata de Precizie Masurata       : {precision:.2f}%")
print(f"False-Positive Rate (Erori)     : {fp_rate:.2f}%")