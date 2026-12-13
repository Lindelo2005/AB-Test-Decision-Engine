import pandas as pd

def load_cookie_cats(path="data/cookie_cats.csv"):
    df = pd.read_csv(path)
    df["retention_1"] = df["retention_1"].astype(bool)
    df["retention_7"] = df["retention_7"].astype(bool)
    summary = df.groupby("version").agg(
        users=("userid", "count"),
        retention_1=("retention_1", "sum"),
        retention_7=("retention_7", "sum"),
        avg_rounds=("sum_gamerounds", "mean"),
    ).reset_index()
    return df, summary

if __name__ == "__main__":
    df, summary = load_cookie_cats()
    print(summary)