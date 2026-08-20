
import glob
import os
import re
import pandas as pd


def find_column_by_keywords(columns, keywords):
    for col in columns:
        col_clean = col.strip().lower()
        if any(k in col_clean for k in keywords):
            return col
    return None


def build_transparency_pool(input_dir: str = "data/transparency", output_file: str = "data/spend_pool.csv"):
    files = glob.glob(os.path.join(input_dir, "*.csv"))
    if not files:
        print(f" Nu s-au gasit fisiere CSV in {input_dir}")
        return pd.DataFrame()

    print(f" Incarcam si normalizam {len(files)} fisiere din {input_dir}...")
    frames = []

    for file_path in files:
        filename = os.path.basename(file_path)
        try:
            df = pd.read_csv(file_path, dtype=str, encoding_errors="replace")


            supp_col = find_column_by_keywords(df.columns, [
                "supplier name", "supplier", "vendor name", "vendor", "merchant", "recipient"
            ])


            vat_col = find_column_by_keywords(df.columns, [
                "vat registration num", "vat registration number", "vat reg no",
                "vat number", "supplier vat", "vat_no", "vat"
            ])

            if supp_col and vat_col:
                temp_df = df.dropna(subset=[supp_col, vat_col]).copy()
                pc_col = find_column_by_keywords(temp_df.columns, [
                    "supplier postcode", "supplier post code", "postcode", "post code", "zip"
                ])
                if pc_col:
                    subset = temp_df[[supp_col, vat_col, pc_col]].copy()
                    subset.columns = ["supplier_raw", "vat_raw", "postcode_raw"]
                else:
                    subset = temp_df[[supp_col, vat_col]].copy()
                    subset.columns = ["supplier_raw", "vat_raw"]
                    subset["postcode_raw"] = ""
                subset["source_file"] = filename
                frames.append(subset)
                print(f"   {filename}: {len(subset):,} randuri preluate")
            else:
                print(f"   {filename}: Lipseste coloana de furnizor sau VAT")

        except Exception as e:
            print(f"  {filename}: {e}")

    if not frames:
        print(" Niciun fisier nu contine perechi Supplier - VAT.")
        return pd.DataFrame()

    pool_df = pd.concat(frames, ignore_index=True)


    pool_df["supplier_raw"] = pool_df["supplier_raw"].astype(str).str.strip()
    pool_df["vat_raw"] = pool_df["vat_raw"].astype(str).str.strip()
    pool_df["postcode_raw"] = pool_df["postcode_raw"].fillna("").astype(str).str.strip()
    pool_df = pool_df[pool_df["vat_raw"].str.len() > 0]


    pool_df = pool_df.drop_duplicates(subset=["supplier_raw", "vat_raw"])

    pool_df.to_csv(output_file, index=False)
    print(f"\n Pool finalizat: {len(pool_df):,} perechi unice salvate in {output_file}")

    return pool_df


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    input_dir = os.path.join(project_root, "data", "transparency")
    output_file = os.path.join(project_root, "data", "spend_pool.csv")
    build_transparency_pool(input_dir, output_file)