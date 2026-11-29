import numpy as np   # numerical tools (used here for np.nan)
import pandas as pd  # tables (DataFrame)


def filter_data(df: pd.DataFrame, origins: list, first_month: int, last_month: int) -> pd.DataFrame:
    """
    Keeps only the rows for the selected origins and the selected range of months.
    first_month and last_month are numbers from 1 (January) to 12 (December).
    """
    # isin() checks the origin; .dt.month.between() checks the month range.
    # The & operator combines both conditions (both must be True).
    mask = df["region"].isin(origins) & df["mois"].dt.month.between(first_month, last_month)
    return df[mask]


def monthly_series(df: pd.DataFrame, value_column: str) -> pd.DataFrame:
    """
    Returns one row per month and per origin, with the sum of value_column.
    Used for the time-series line chart.
    """
    # groupby with two keys: one total per (month, origin) pair
    return df.groupby(["mois", "region"], as_index=False)[value_column].sum()


def evolution_by_origin(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """
    For each origin, compares overnight stays of 'year' with 'year - 1',
    using only the months available for 'year' (so a partial year is fair).
    Returns a table with nights_n, nights_n1 and change_pct.
    """
    # Last month available for the chosen year (e.g. 6 if data stops in June)
    last_month = df.loc[df["annee"] == year, "mois"].dt.month.max()
    if pd.isna(last_month):
        # No data for this year: return an empty table with the expected columns
        return pd.DataFrame(columns=["region", "nights_n", "nights_n1", "change_pct"])

    # Keep Jan to last_month, for all years
    same_months = df[df["mois"].dt.month <= last_month]

    # Sum of nights per origin for year N, and for year N-1
    nights_n = (
        same_months[same_months["annee"] == year]
        .groupby("region")["nuitees"].sum()
        .rename("nights_n")
    )
    nights_n1 = (
        same_months[same_months["annee"] == year - 1]
        .groupby("region")["nuitees"].sum()
        .rename("nights_n1")
    )

    # Put both columns side by side; fillna(0) handles origins missing in one year
    table = pd.concat([nights_n, nights_n1], axis=1).fillna(0).reset_index()

    # Replace 0 by NaN before dividing, to avoid a division by zero
    table["change_pct"] = (
        (table["nights_n"] - table["nights_n1"]) / table["nights_n1"].replace(0, np.nan) * 100
    )
    return table.sort_values("nights_n", ascending=False).reset_index(drop=True)


def monthly_heatmap(df: pd.DataFrame, value_column: str) -> pd.DataFrame:
    """
    Builds a table with years in rows and months (1 to 12) in columns.
    Shows seasonality: which months are busy, and how that changes each year.
    """
    # Add a helper column with the month number (1 to 12)
    data = df.assign(month_num=df["mois"].dt.month)

    # pivot_table: rows = years, columns = months, cells = sum of value_column
    return data.pivot_table(
        index="annee", columns="month_num", values=value_column, aggfunc="sum"
    )