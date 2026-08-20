
import glob
import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
transparency_dir = os.path.join(project_root, "data", "transparency")
files = glob.glob(os.path.join(transparency_dir, "*.csv"))

if not files:
    print(f"Nu s-au gasit fisiere CSV in: {transparency_dir}")
    exit()



summary = []

for f in files:
    filename = os.path.basename(f)
    try:

        df = pd.read_csv(f, nrows=2, encoding_errors="replace")
        cols = [c.strip() for c in df.columns]


        supplier_col = [c for c in cols if any(k in c.lower() for k in ["supplier", "vendor", "merchant", "recipient"])]
        vat_col = [c for c in cols if
                   any(k in c.lower() for k in ["vat", "tax", "vat registration", "vat number", "vat_no"])]

        summary.append({
            "File": filename,
            "Total_Cols": len(cols),
            "Supplier_Col": supplier_col[0] if supplier_col else "LIPSESTE",
            "VAT_Col": vat_col[0] if vat_col else "LIPSESTE",
            "All_Columns": cols
        })
    except Exception as e:
        print(f"Eroare la citirea {filename}: {e}")


for s in summary:
    print(f"Fisier: {s['File']}")
    print(f"  - Coloana Furnizor : {s['Supplier_Col']}")
    print(f"  - Coloana VAT      : {s['VAT_Col']}")

    print("-" * 50)