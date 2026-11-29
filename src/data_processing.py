#loading, cleaning and quality control

import pandas as pd

#corresponding names of the columns for simplicity, accents etc

NOM_COLONNES = {
"Mois": "mois",
    "Region": "region",
    "Nombre de touristes": "touristes",
    "Nombre de croisièristes": "croisieristes",
    "Nuitées touristiques": "nuitees",
    "Durée de séjour moyenne": "duree_sejour",
}


def loading_data(path:str) -> pd.DataFrame:
    """
    reads csv and returns a dataframe
    :param path:
    :return:
    """
    return pd.read_csv(path, sep=";", encoding="utf-8", decimal=",") #pour que ca confonde pas les sep et les virgules

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    renaming columns, converting types and suppress duplicates
    returning clean copy of the dataframe
    :param df:
    :return:
    """
    df = df.copy() #copy pour pas modif le dataframe de base

    df = df.rename(columns = NOM_COLONNES)
    df["mois"] = pd.to_datetime(df["mois"], errors="coerce")
    df["region"] = df["region"].str.strip() #enlever les espaces au début et à la fin des noms de région

    df = df.drop_duplicates()

    return df.reset_index(drop=True) #dataset nettoyé et index réinitialisés


def check_quality(df: pd.DataFrame) -> None:
    """
    displays quality control report
    only checking not modifying anything
    :param df:
    :return:
    """

    print("\nMissing values per column :")
    print(df.isna().sum())

    print("\nCovered Period, first and last date:", df["mois"].min(), "->", df["mois"].max())

    print("\nRepresented regions :")
    print(df["region"].value_counts())

    #negative values : impossible pour effectif ou nuitées, colonnes qui sont numériques
    numerical_columns = df.select_dtypes("number").columns
    print("\nNumber of negative values for numerical columns :")
    print((df[numerical_columns] < 0).sum())

if __name__ == "__main__":
    raw = loading_data("data/11201.csv")

    print("Types before cleaning :")
    print(raw.dtypes)

    df = clean_data(raw)
    print(df.dtypes)

    check_quality(df)



