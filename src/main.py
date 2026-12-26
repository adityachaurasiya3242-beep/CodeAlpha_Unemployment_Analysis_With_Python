from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt



ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

FILE_1 = DATA_DIR / "Unemployment in India.csv"
FILE_2 = DATA_DIR / "Unemployment_Rate_upto_11_2020.csv"

RATE = "Estimated Unemployment Rate (%)"
EMPLOYED = "Estimated Employed"
PARTICIPATION = "Estimated Labour Participation Rate (%)"



def load_dataset(file_path):
    """Read a CSV, standardize column names, parse dates and clean numeric data."""
    if not file_path.exists():
        raise FileNotFoundError(
            f"Could not find {file_path}. Check that both CSV files are in the data folder."
        )

    df = pd.read_csv(file_path)

    
    df.columns = df.columns.str.strip()

    required = ["Region", "Date", RATE, EMPLOYED, PARTICIPATION]
    missing_columns = [col for col in required if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing expected columns in {file_path.name}: {missing_columns}")

    
    df["Date"] = pd.to_datetime(
        df["Date"].astype(str).str.strip(),
        dayfirst=True,
        errors="coerce"
    )

   
    for col in [RATE, EMPLOYED, PARTICIPATION]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    
    for col in ["Region", "Frequency", "Area", "Region.1"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    rows_before = len(df)
    df = df.dropna(subset=["Region", "Date", RATE]).copy()
    rows_removed = rows_before - len(df)

    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df["Year"] = df["Date"].dt.year
    df["Month_Number"] = df["Date"].dt.month

    print(f"\nLoaded: {file_path.name}")
    print(f"Rows before cleaning: {rows_before}")
    print(f"Rows after cleaning:  {len(df)}")
    print(f"Rows removed:         {rows_removed}")

    return df



def explore_data(df, dataset_name):
    print(f"\n{'=' * 65}")
    print(f"EXPLORATORY DATA ANALYSIS: {dataset_name}")
    print("=" * 65)

    print("\nDataset shape:", df.shape)
    print("\nColumn names:\n", df.columns.tolist())
    print("\nMissing values:\n", df.isna().sum())
    print("\nSummary statistics:\n", df[[RATE, EMPLOYED, PARTICIPATION]].describe().round(2))
    print("\nDate range:", df["Date"].min().date(), "to", df["Date"].max().date())
    print("Number of regions:", df["Region"].nunique())


    df.to_csv(OUTPUT_DIR / f"{dataset_name.lower().replace(' ', '_')}_cleaned.csv", index=False)


def monthly_average(df):
    """Mean of available region (or region-area) observations in each month."""
    return df.groupby("Month")[RATE].mean().sort_index()


def save_monthly_summaries(df1, df2):
    monthly_1 = monthly_average(df1).rename("Dataset 1 average unemployment (%)")
    monthly_2 = monthly_average(df2).rename("Dataset 2 average unemployment (%)")

    monthly_1.to_csv(OUTPUT_DIR / "dataset1_monthly_average.csv")
    monthly_2.to_csv(OUTPUT_DIR / "dataset2_monthly_average.csv")

    print("\nDataset 1 monthly average unemployment (%):")
    print(monthly_1.round(2).to_string())
    print("\nDataset 2 monthly average unemployment (%):")
    print(monthly_2.round(2).to_string())

    return monthly_1, monthly_2




def covid_period_analysis(df, dataset_name):
    """
    Compare three descriptive periods in 2020:
    Jan-Feb: pre-disruption baseline
    Mar-May: initial COVID disruption
    Jun-Oct: subsequent period
    Dataset 1 ends in June, so its subsequent period contains June only.
    """
    periods = {
        "Pre-disruption (Jan-Feb 2020)": ("2020-01-01", "2020-02-29"),
        "Initial disruption (Mar-May 2020)": ("2020-03-01", "2020-05-31"),
        "Subsequent period (Jun-Oct 2020)": ("2020-06-01", "2020-10-31"),
    }

    rows = []
    for label, (start, end) in periods.items():
        subset = df[df["Date"].between(start, end)]
        rows.append({
            "Period": label,
            "Average unemployment rate (%)": subset[RATE].mean(),
            "Average labour participation rate (%)": subset[PARTICIPATION].mean(),
            "Average estimated employed": subset[EMPLOYED].mean(),
            "Observations": len(subset)
        })

    result = pd.DataFrame(rows)
    result.to_csv(OUTPUT_DIR / f"{dataset_name.lower().replace(' ', '_')}_covid_comparison.csv", index=False)

    print(f"\nCOVID-period comparison: {dataset_name}")
    print(result.round(2).to_string(index=False))
    return result




def plot_monthly_trend(monthly_1, monthly_2):
    plt.figure(figsize=(12, 6))
    plt.plot(monthly_1.index, monthly_1.values, marker="o", label="Dataset 1")
    plt.plot(monthly_2.index, monthly_2.values, marker="s", label="Dataset 2")
    plt.axvspan(
        pd.Timestamp("2020-03-01"),
        pd.Timestamp("2020-05-31"),
        alpha=0.15,
        label="Initial COVID disruption"
    )
    plt.title("Monthly Average Unemployment Rate in India")
    plt.xlabel("Month")
    plt.ylabel("Average unemployment rate (%)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "01_monthly_unemployment_trend.png", dpi=300)
    plt.show()


def plot_rural_urban(df1):
    if "Area" not in df1.columns:
        print("Area column not found; skipping rural/urban chart.")
        return

    area_monthly = df1.groupby(["Month", "Area"])[RATE].mean().unstack()

    ax = area_monthly.plot(figsize=(12, 6), marker="o")
    ax.axvspan(
        pd.Timestamp("2020-03-01"),
        pd.Timestamp("2020-05-31"),
        alpha=0.15,
        label="Initial COVID disruption"
    )
    ax.set_title("Rural vs Urban Unemployment Rate")
    ax.set_xlabel("Month")
    ax.set_ylabel("Average unemployment rate (%)")
    ax.grid(alpha=0.3)
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "02_rural_vs_urban.png", dpi=300)
    plt.show()

    area_summary = df1.groupby("Area")[RATE].mean().sort_values(ascending=False)
    area_summary.to_csv(OUTPUT_DIR / "rural_urban_summary.csv")
    print("\nAverage unemployment by area:")
    print(area_summary.round(2).to_string())


def plot_regional_comparison(df2):
    regional = df2.groupby("Region")[RATE].mean().sort_values()
    regional.to_csv(OUTPUT_DIR / "regional_unemployment_average.csv")

    plt.figure(figsize=(10, 9))
    plt.barh(regional.index, regional.values)
    plt.title("Average Unemployment Rate by Region (Dataset 2)")
    plt.xlabel("Average unemployment rate (%)")
    plt.ylabel("Region")
    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "03_regional_unemployment.png", dpi=300)
    plt.show()

    print("\nFive regions with highest average unemployment:")
    print(regional.tail(5).sort_values(ascending=False).round(2).to_string())
    print("\nFive regions with lowest average unemployment:")
    print(regional.head(5).round(2).to_string())


def plot_labour_participation(df2):
    monthly = df2.groupby("Month")[PARTICIPATION].mean()

    plt.figure(figsize=(12, 5))
    plt.plot(monthly.index, monthly.values, marker="o")
    plt.axvspan(
        pd.Timestamp("2020-03-01"),
        pd.Timestamp("2020-05-31"),
        alpha=0.15,
        label="Initial COVID disruption"
    )
    plt.title("Monthly Labour Force Participation Rate")
    plt.xlabel("Month")
    plt.ylabel("Average labour participation rate (%)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "04_labour_participation.png", dpi=300)
    plt.show()




def seasonal_pattern_check(df, dataset_name):
    """
    This is only a descriptive month-of-year comparison.
    With less than two full years of observations, it cannot establish
    a reliable recurring seasonal pattern.
    """
    by_month = df.groupby("Month_Number")[RATE].mean()
    by_month.index.name = "Calendar month"
    by_month.to_csv(OUTPUT_DIR / f"{dataset_name.lower().replace(' ', '_')}_month_of_year.csv")

    print(f"\nMonth-of-year averages ({dataset_name}; descriptive only):")
    print(by_month.round(2).to_string())




def main():
    df1 = load_dataset(FILE_1)
    df2 = load_dataset(FILE_2)

    explore_data(df1, "Dataset 1")
    explore_data(df2, "Dataset 2")

    monthly_1, monthly_2 = save_monthly_summaries(df1, df2)

    covid_period_analysis(df1, "Dataset 1")
    covid_period_analysis(df2, "Dataset 2")

    plot_monthly_trend(monthly_1, monthly_2)
    plot_rural_urban(df1)
    plot_regional_comparison(df2)
    plot_labour_participation(df2)

    seasonal_pattern_check(df1, "Dataset 1")
    seasonal_pattern_check(df2, "Dataset 2")

    print("\nAnalysis complete.")
    print(f"Charts, cleaned data and summary tables are saved in:\n{OUTPUT_DIR}")


if __name__ == "__main__":
    main()
