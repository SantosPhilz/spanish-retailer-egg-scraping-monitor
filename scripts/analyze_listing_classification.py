"""
Analyze cleaned egg listing classification output.
"""

from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/sample_egg_listing_classification.csv")
OUTDIR = Path("outputs")
OUTDIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)

summary = (
    df.groupby(["retailer", "product_type", "cage_free"], dropna=False)
      .size()
      .reset_index(name="listing_count")
)

summary.to_csv(OUTDIR / "listing_summary_by_retailer.csv", index=False)

hen = df[df["product_type"].eq("hen_shell_eggs")].copy()
hen_summary = (
    hen.groupby(["retailer", "cage_free"], dropna=False)
       .size()
       .reset_index(name="listing_count")
)

hen_summary.to_csv(OUTDIR / "hen_shell_egg_summary.csv", index=False)

print("Saved summary outputs in outputs/")
