import pandas as pd
import sys
import os


def generate_sample(input_path: str, n_samples: int = 200):
    print(f" Se incarca datele din: {input_path}")
    df = pd.read_csv(input_path, dtype=str, low_memory=False)


    active = df[df["CompanyStatus"].str.strip().str.lower() == "active"]
    print(f" Total companii active identificate: {len(active):,}")


    sample = active.sample(n=n_samples, random_state=42)


    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    output_path = os.path.join(project_root, "data", "sample.csv")


    sample.to_csv(output_path, index=False)
    print(f" Esantionul de {n_samples} companii a fost salvat in {output_path}")


    if "Accounts.AccountCategory" in sample.columns:

        print(sample["Accounts.AccountCategory"].value_counts())


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    default_path = os.path.join(project_root, "data", "BasicCompanyData-2026-08-01-part1_7.csv")

    path = sys.argv[1] if len(sys.argv) > 1 else default_path
    generate_sample(path)