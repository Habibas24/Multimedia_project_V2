from pathlib import Path

import matplotlib.pyplot as plt

from analysis import load_data, add_macro_shares

COLORS = {"protein": "#1f8a8a", "carbs": "#e0a42b", "fat": "#d9585b"}

# Charts are saved in analysis/charts/ (created automatically)
OUT_DIR = Path(__file__).resolve().parent / "charts"
OUT_DIR.mkdir(exist_ok=True)

df = add_macro_shares(load_data())


def plot_calories():
    """Horizontal bar chart of calories per food, colored by dominant macro."""
    d = df.sort_values("kcal")
    plt.figure(figsize=(9, 11))
    plt.barh(d["name"], d["kcal"], color=d["dominant"].map(COLORS))
    plt.title("Calories per 100 g (color = dominant macronutrient)")
    plt.xlabel("Calories (kcal)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS.values()]
    plt.legend(handles, [k.capitalize() for k in COLORS], loc="lower right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "chart_calories.png", dpi=150)


def plot_macro_share():
    """Stacked bar showing how each food's calories split between macros."""
    d = df.sort_values("fat_pct")
    plt.figure(figsize=(9, 11))
    plt.barh(d["name"], d["protein_pct"], color=COLORS["protein"], label="Protein")
    plt.barh(d["name"], d["carbs_pct"], left=d["protein_pct"],
             color=COLORS["carbs"], label="Carbs")
    plt.barh(d["name"], d["fat_pct"], left=d["protein_pct"] + d["carbs_pct"],
             color=COLORS["fat"], label="Fat")
    plt.title("Share of calories by macronutrient (%)")
    plt.xlabel("% of calories")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "chart_macro_share.png", dpi=150)


def plot_fat_vs_calories():
    """Scatter plot of fat vs calories, labeling the five highest-calorie foods."""
    plt.figure(figsize=(7, 5))
    plt.scatter(df["fat"], df["kcal"], color=COLORS["fat"])
    for _, row in df.nlargest(5, "kcal").iterrows():
        plt.annotate(row["name"], (row["fat"], row["kcal"]), fontsize=8,
                     xytext=(4, 4), textcoords="offset points")
    corr = df["fat"].corr(df["kcal"])
    plt.title(f"Fat vs calories (correlation = {corr:.2f})")
    plt.xlabel("Fat (g per 100 g)")
    plt.ylabel("Calories (kcal)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "chart_fat_vs_kcal.png", dpi=150)


def plot_dominant_macro():
    """Pie chart of how many foods are dominated by each macronutrient."""
    counts = df["dominant"].value_counts()
    plt.figure(figsize=(5, 5))
    plt.pie(counts, labels=[k.capitalize() for k in counts.index],
            autopct="%1.0f%%", colors=[COLORS[k] for k in counts.index])
    plt.title("Dominant macronutrient by number of foods")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "chart_dominant_macro.png", dpi=150)


def plot_correlation():
    """Bar chart of how strongly each nutrient correlates with calories."""
    corr = df[["protein", "carbs", "fat"]].corrwith(df["kcal"])
    plt.figure(figsize=(5, 4))
    plt.bar([k.capitalize() for k in corr.index], corr.values,
            color=[COLORS[k] for k in corr.index])
    plt.ylim(0, 1)
    plt.title("Correlation with calories")
    plt.ylabel("Correlation coefficient")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "chart_correlation.png", dpi=150)


if __name__ == "__main__":
    plot_calories()
    plot_macro_share()
    plot_fat_vs_calories()
    plot_dominant_macro()
    plot_correlation()
    print(f"Saved 5 charts in: {OUT_DIR}")
    plt.show()
