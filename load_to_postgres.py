import os
import pandas as pd
from sqlalchemy import create_engine, text

DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "dbname":   "fifa_world_cup",
    "user":     "postgres",
    "password": "2411",
}

TABLE_NAME = "wc_matches"
CSV_PATH   = "matches_1930_2022.csv"


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    numeric_cols = [
        "home_score", "away_score", "attendance", "year",
        "home_xg", "away_xg", "home_penalty", "away_penalty",
        "home_red_card", "away_red_card", "home_own_goal", "away_own_goal",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def main():
    # 1. Read CSV
    print(f"Reading {CSV_PATH} …")
    df = pd.read_csv(CSV_PATH)
    print(f"  Loaded {len(df):,} rows × {len(df.columns)} columns")

    # 2. Clean
    df = clean_dataframe(df)

    # 3. Connect to PostgreSQL — build conn string from DB_CONFIG
    cfg = DB_CONFIG
    conn_str = (
        f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}"
        f"@{cfg['host']}:{cfg['port']}/{cfg['dbname']}"
    )
    print(f"\nConnecting to PostgreSQL at {cfg['host']}:{cfg['port']}/{cfg['dbname']} …")
    engine = create_engine(conn_str)

    # Quick connection test
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        print(f"  Connected: {result.fetchone()[0]}")

    # 4. Write to database
    print(f"\nWriting to table '{TABLE_NAME}' …")
    df.to_sql(
        name=TABLE_NAME,
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=500,
        method="multi",
    )
    print(f"  Done! {len(df):,} rows written to '{TABLE_NAME}'.")

    # 5. Sanity check
    with engine.connect() as conn:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME}")).scalar()
        print(f"\nRow count from DB: {count:,} ✓")


if __name__ == "__main__":
    main()