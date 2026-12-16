from pathlib import Path

import pandas as pd

# The CSV lives in the data/ folder, one level above this file's folder
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "food_database.csv"

MACRO_COLS = ["kcal", "protein", "carbs", "fat"]


def load_data(path=CSV_PATH):
    """Load the food database and use short column names."""
    df = pd.read_csv(path)
    return df.rename(columns={
        "calories_per_100g": "kcal",
        "protein_per_100g": "protein",
        "carbs_per_100g": "carbs",
        "fat_per_100g": "fat",
    })


def add_macro_shares(df):
    """Add each macronutrient's share of total calories (protein/carbs = 4 kcal per g, fat = 9 kcal per g)."""
    df = df.copy()
    total = 4 * df["protein"] + 4 * df["carbs"] + 9 * df["fat"]
    df["protein_pct"] = 4 * df["protein"] / total * 100
    df["carbs_pct"] = 4 * df["carbs"] / total * 100
    df["fat_pct"] = 9 * df["fat"] / total * 100
    df["calc_kcal"] = total
    df["kcal_diff"] = df["kcal"] - total
    df["dominant"] = (
        df[["protein_pct", "carbs_pct", "fat_pct"]]
        .idxmax(axis=1)
        .str.replace("_pct", "", regex=False)
    )
    return df


def main():
    df = add_macro_shares(load_data())

    print("=== Dataset overview ===")
    print("Rows, columns:", df.shape)
    print("\nMissing values:\n", df.isna().sum())
    print("\nDuplicated names:", df["name"].duplicated().sum())

    print("\n=== Summary statistics (per 100 g) ===")
    print(df[MACRO_COLS].describe().round(2))
    print("\nMedian calories:", df["kcal"].median())

    print("\n=== Rankings ===")
    print("\nTop 5 by calories:\n", df.nlargest(5, "kcal")[["name", "kcal"]].to_string(index=False))
    print("\nLowest 5 by calories:\n", df.nsmallest(5, "kcal")[["name", "kcal"]].to_string(index=False))
    print("\nTop 5 by protein:\n", df.nlargest(5, "protein")[["name", "protein"]].to_string(index=False))
    print("\nTop 5 by carbs:\n", df.nlargest(5, "carbs")[["name", "carbs"]].to_string(index=False))
    print("\nTop 5 by fat:\n", df.nlargest(5, "fat")[["name", "fat"]].to_string(index=False))

    print("\n=== Correlation with calories ===")
    print(df[MACRO_COLS].corr()["kcal"].round(2))

    print("\n=== Dominant macronutrient (largest share of calories) ===")
    print(df["dominant"].value_counts())

    print("\n=== Data quality check ===")
    print("Largest gap between listed kcal and kcal calculated from macros (4/4/9):")
    worst = df.reindex(df["kcal_diff"].abs().sort_values(ascending=False).index).head(5)
    print(worst[["name", "kcal", "calc_kcal", "kcal_diff"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
