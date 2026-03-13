from csv import QUOTE_NONNUMERIC
from pathlib import Path

import pandas as pd


DEPT = "15"
DATA_DIR = Path("data")
OUTPUT_DIR = Path("clean")
FILE_SEPARATORS = {
    "regions.csv": ",",
    "departements.csv": ",",
    "communes.csv": ",",
    "candidats-2026.csv": ";",
    "insee_communes.csv": ";",
}

def read_csv(filename, dtype):
    path = DATA_DIR / filename
    return pd.read_csv(
        path,
        sep=FILE_SEPARATORS[filename],
        dtype=dtype,
        encoding="utf-8-sig",
        keep_default_na=False,
        low_memory=False,
    )


def write_csv(dataframe, filename):
    OUTPUT_DIR.mkdir(exist_ok=True)
    dataframe.to_csv(
        OUTPUT_DIR / filename,
        sep=",",
        index=False,
        quoting=QUOTE_NONNUMERIC,
        encoding="utf-8-sig",
    )


def main():
    df_deps = read_csv("departements.csv", dtype=str)
    df_deps["code_departement"] = df_deps["code_departement"].str.zfill(2)
    df_deps["code_region"] = df_deps["code_region"].str.zfill(2)
    df_deps = df_deps[df_deps["code_departement"] == DEPT].copy()
    write_csv(df_deps, "departements.csv")

    region_codes = df_deps["code_region"].dropna().unique().tolist()

    df_regions = read_csv("regions.csv", dtype=str)
    df_regions["code_region"] = df_regions["code_region"].str.zfill(2)
    df_regions = df_regions[df_regions["code_region"].isin(region_codes)].copy()
    write_csv(df_regions, "regions.csv")

    df_communes = read_csv(
        "communes.csv",
        dtype={
            "code_commune_INSEE": str,
            "code_departement": str,
            "code_region": str,
        },
    )
    df_communes["code_commune_INSEE"] = df_communes["code_commune_INSEE"].str.zfill(5)
    df_communes["code_departement"] = df_communes["code_departement"].str.zfill(2)
    df_communes["code_region"] = df_communes["code_region"].str.zfill(2)
    df_communes = df_communes[
        [
            "code_commune_INSEE",
            "nom_commune",
            "latitude",
            "longitude",
            "code_departement",
            "code_region",
        ]
    ].copy()
    df_communes = df_communes[df_communes["code_departement"] == DEPT].copy()
    df_communes = df_communes.drop_duplicates(subset="code_commune_INSEE")
    write_csv(df_communes, "communes.csv")

    df_candidats = read_csv(
        "candidats-2026.csv",
        dtype={
            "Code département": str,
            "Code circonscription": str,
            "CC": str,
        },
    )
    df_candidats["Code département"] = df_candidats["Code département"].str.zfill(2)
    df_candidats["Code circonscription"] = df_candidats["Code circonscription"].str.zfill(5)
    df_candidats = df_candidats[df_candidats["Code département"] == DEPT].copy()
    df_candidats = df_candidats[
        df_candidats["Tête de liste"].str.strip().str.upper() == "OUI"
    ].copy()
    write_csv(df_candidats, "candidats-2026.csv")

    df_insee = read_csv(
        "insee_communes.csv",
        dtype={"CODGEO": str, "REG": str, "DEP": str},
    )
    df_insee["DEP"] = df_insee["DEP"].str.zfill(2)
    df_insee["REG"] = df_insee["REG"].str.zfill(2)
    df_insee["CODGEO"] = df_insee["CODGEO"].str.zfill(5)
    df_insee = df_insee[df_insee["DEP"] == DEPT].copy()
    write_csv(df_insee, "insee_communes.csv")

    print(f"Departement filtre : {DEPT}")
    print(f"regions.csv -> {len(df_regions)} lignes")
    print(f"departements.csv -> {len(df_deps)} lignes")
    print(f"communes.csv -> {len(df_communes)} lignes")
    print(f"candidats-2026.csv -> {len(df_candidats)} lignes")
    print(f"insee_communes.csv -> {len(df_insee)} lignes")


if __name__ == "__main__":
    main()
