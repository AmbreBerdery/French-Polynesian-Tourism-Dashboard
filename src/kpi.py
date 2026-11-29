import pandas as pd  # library to manipulate tables (DataFrame)

# Regions to exclude: total rows already computed by the producer,
# which would count nights twice.
# To complete after checking df["region"].unique().
REGIONS_TO_EXCLUDE = []  # example: ["Polynésie française"]


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Removes total rows and adds an 'annee' (year) column.
    Returns a copy: the original DataFrame is not modified.
    """
    # isin() returns True for regions in the list; ~ inverts the selection
    df = df[~df["region"].isin(REGIONS_TO_EXCLUDE)].copy()

    # .dt.year extracts the year from a date column
    df["annee"] = df["mois"].dt.year
    return df


def kpi_total_nights(df: pd.DataFrame, year: int) -> float:
    """KPI 1: total number of overnight stays for a given year."""
    # Keep the rows of that year, then sum the 'nuitees' column
    return df.loc[df["annee"] == year, "nuitees"].sum()


def kpi_nights_evolution(df: pd.DataFrame, year: int):
    """
    KPI 2: percentage change in overnight stays, year N vs year N-1.
    Compares only the months available for year N, so a partial year
    is not compared with a full one.
    Returns None if data for year N or N-1 is missing.
    """
    # Last month available for year N (e.g. 7 if data goes up to July)
    last_month = df.loc[df["annee"] == year, "mois"].dt.month.max()
    if pd.isna(last_month):
        return None  # no data for this year

    # Same period (January to last_month) for both years
    period_n = df[(df["annee"] == year) & (df["mois"].dt.month <= last_month)]
    period_n1 = df[(df["annee"] == year - 1) & (df["mois"].dt.month <= last_month)]

    total_n = period_n["nuitees"].sum()
    total_n1 = period_n1["nuitees"].sum()

    if total_n1 == 0:
        return None  # avoid division by zero

    # Classic formula: (current - previous) / previous x 100
    return (total_n - total_n1) / total_n1 * 100


def ranking_regions(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """
    Returns a table of regions sorted by overnight stays (highest first),
    with each region's share of the total. Used for KPI 3, KPI 4 and rankings.
    """
    # Sum of overnight stays per region for the chosen year
    by_region = (
        df[df["annee"] == year]
        .groupby("region", as_index=False)["nuitees"]
        .sum()
        .sort_values("nuitees", ascending=False)  # largest to smallest
    )

    total = by_region["nuitees"].sum()

    # Share of each region as a percentage of the total
    by_region["share_pct"] = by_region["nuitees"] / total * 100
    return by_region.reset_index(drop=True)


def kpi_top_origin_market(ranking: pd.DataFrame) -> str:
    """KPI 3: name of the origin region with the most overnight stays in polynesia."""
    # The first row of the sorted ranking is the top region
    return ranking.iloc[0]["region"]


def kpi_top_region_share(ranking: pd.DataFrame) -> float:
    """KPI 4: share (%) of the top region in the total."""
    return ranking.iloc[0]["share_pct"]


def kpi_weighted_stay_duration(df: pd.DataFrame, year: int) -> float:
    """
    KPI 5: average stay duration, weighted by the number of tourists.
    A simple average of regions would give a wrong result.
    """
    data = df[df["annee"] == year]

    # Sum of (duration x tourists), divided by total tourists
    return (data["duree_sejour"] * data["touristes"]).sum() / data["touristes"].sum()


if __name__ == "__main__":

    from data_processing import loading_data, clean_data  # neighbouring file in src/

    df = prepare_data(clean_data(loading_data("data/11201.csv")))
    year = df["annee"].max()  # latest year available

    print(f"Year analysed: {year}")
    print("KPI 1 - Total overnight stays:", kpi_total_nights(df, year))
    print("KPI 2 - Change vs N-1 (%):", kpi_nights_evolution(df, year))

    ranking = ranking_regions(df, year)
    print("KPI 3 - Top region:", kpi_top_origin_market(ranking))
    print("KPI 4 - Share of top region (%):", round(kpi_top_region_share(ranking), 1))
    print("KPI 5 - Weighted stay duration (days):", round(kpi_weighted_stay_duration(df, year), 1))

    print("\nFull ranking:")
    print(ranking)