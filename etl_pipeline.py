"""ETL pipeline for Marketing ROI capstone.
Author: Ram
Note: This script is a cleaned-up version of the logic used in analysis.ipynb.
"""

import os
import pandas as pd
import numpy as np

# ---------- CONFIG ----------

PROJECT_PATH = "/content/drive/MyDrive/RAM KUMAR V_Capstone_MarketingROI"
RAW_PATH = os.path.join(PROJECT_PATH, "data_raw")
DATA_PATH = os.path.join(PROJECT_PATH, "data")

os.makedirs(DATA_PATH, exist_ok=True)


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardise column names: lower case, underscores, trimmed."""
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    return df


def load_raw_data():
    """Load all raw input files from data_raw folder."""
    users       = pd.read_csv(os.path.join(RAW_PATH, "users.csv"))
    campaigns   = pd.read_csv(os.path.join(RAW_PATH, "campaigns.csv"))
    sessions    = pd.read_csv(os.path.join(RAW_PATH, "sessions.csv"))
    orders      = pd.read_csv(os.path.join(RAW_PATH, "orders.csv"))
    ad_spend    = pd.read_csv(os.path.join(RAW_PATH, "ad_spend_daily.csv"))
    order_items = pd.read_csv(os.path.join(RAW_PATH, "order_items.csv"))
    products    = pd.read_json(os.path.join(RAW_PATH, "products.json"))

    # Clean columns
    users       = clean_columns(users)
    campaigns   = clean_columns(campaigns)
    sessions    = clean_columns(sessions)
    orders      = clean_columns(orders)
    ad_spend    = clean_columns(ad_spend)
    order_items = clean_columns(order_items)
    products    = clean_columns(products)

    return users, campaigns, sessions, orders, ad_spend, order_items, products


def build_fact_sessions(users, sessions, orders) -> pd.DataFrame:
    """Build fact_sessions.csv (1 row per session)."""
    users["signup_date"] = pd.to_datetime(users["signup_date"], errors="coerce")
    sessions["session_ts"] = pd.to_datetime(sessions["session_ts"], errors="coerce")

    # Merge user info
    sessions_merged = sessions.merge(
        users[["user_id", "signup_date", "city_tier", "segment", "preferred_device"]],
        on="user_id",
        how="left",
    )

    # is_new_user flag
    sessions_merged["is_new_user"] = (
        sessions_merged["session_ts"].dt.date
        == sessions_merged["signup_date"].dt.date
    )

    # Orders: rename revenue columns from raw schema
    orders["order_ts"] = pd.to_datetime(orders["order_ts"], errors="coerce")
    orders = orders.rename(
        columns={
            "gross_amount": "gross_revenue",
            "discount_amount": "discount",
            "net_amount": "net_revenue",
        }
    )

    sessions_orders = sessions_merged.merge(
        orders[
            [
                "session_id",
                "order_id",
                "gross_revenue",
                "discount",
                "net_revenue",
            ]
        ],
        on="session_id",
        how="left",
    )

    sessions_orders["purchase_flag"] = (
        sessions_orders["order_id"].notna().astype(int)
    )

    # Fill revenue fields for non-purchases
    for col in ["gross_revenue", "discount", "net_revenue"]:
        sessions_orders[col] = sessions_orders[col].fillna(0)

    fact_sessions = sessions_orders[
        [
            "session_id",
            "user_id",
            "session_ts",
            "device",
            "channel",
            "campaign_id",
            "is_new_user",
            "purchase_flag",
            "order_id",
            "gross_revenue",
            "discount",
            "net_revenue",
            "city_tier",
            "segment",
            "preferred_device",
        ]
    ].copy()

    # Normalise channel values
    fact_sessions["channel"] = (
        fact_sessions["channel"].astype(str).str.strip().str.lower()
    )

    return fact_sessions


def build_fact_campaign_daily(fact_sessions, ad_spend, campaigns) -> pd.DataFrame:
    """Build fact_campaign_daily.csv (1 row per date per campaign)."""

    # Derive date from session_ts
    fact_sessions["session_ts"] = pd.to_datetime(
        fact_sessions["session_ts"], errors="coerce"
    )
    fact_sessions["date"] = fact_sessions["session_ts"].dt.date

    # Aggregate sessions to campaign-date level
    campaign_daily_from_sessions = (
        fact_sessions
        .groupby(["date", "campaign_id", "channel"], as_index=False)
        .agg(
            attributed_sessions=("session_id", "nunique"),
            attributed_orders=("purchase_flag", "sum"),
            attributed_revenue=("net_revenue", "sum"),
        )
    )

    # Prepare ad_spend
    ad_spend["date"] = pd.to_datetime(ad_spend["date"], errors="coerce").dt.date

    # Ensure campaign_id types match
    campaigns["campaign_id"] = campaigns["campaign_id"].astype(str)
    ad_spend["campaign_id"] = ad_spend["campaign_id"].astype(str)
    campaign_daily_from_sessions["campaign_id"] = (
        campaign_daily_from_sessions["campaign_id"].astype(str)
    )

    # Add channel to ad_spend if missing
    if "channel" not in ad_spend.columns:
        ad_spend = ad_spend.merge(
            campaigns[["campaign_id", "channel"]],
            on="campaign_id",
            how="left",
        )

    # Normalise channel
    ad_spend["channel"] = (
        ad_spend["channel"].astype(str).str.strip().str.lower()
    )
    campaign_daily_from_sessions["channel"] = (
        campaign_daily_from_sessions["channel"].astype(str).str.strip().str.lower()
    )

    fact_campaign_daily = ad_spend.merge(
        campaign_daily_from_sessions,
        on=["date", "campaign_id", "channel"],
        how="left",
    )

    # Fill NA for attribution metrics
    for col in ["attributed_sessions", "attributed_orders", "attributed_revenue"]:
        fact_campaign_daily[col] = fact_campaign_daily[col].fillna(0)

    # Derive campaign-level KPIs
    fcd = fact_campaign_daily
    fcd["cpc"] = np.where(fcd["clicks"] > 0, fcd["spend"] / fcd["clicks"], 0)
    fcd["ctr"] = np.where(
        fcd["impressions"] > 0,
        fcd["clicks"] / fcd["impressions"],
        0,
    )
    fcd["cvr"] = np.where(
        fcd["attributed_sessions"] > 0,
        fcd["attributed_orders"] / fcd["attributed_sessions"],
        0,
    )
    fcd["roas"] = np.where(
        fcd["spend"] > 0,
        fcd["attributed_revenue"] / fcd["spend"],
        0,
    )
    fcd["cac"] = np.where(
        fcd["attributed_orders"] > 0,
        fcd["spend"] / fcd["attributed_orders"],
        np.nan,
    )

    fact_campaign_daily = fcd.copy()

    return fact_campaign_daily


def build_fact_channel_daily(fact_campaign_daily: pd.DataFrame) -> pd.DataFrame:
    """Build fact_channel_daily.csv (1 row per date per channel)."""

    # Aggregate campaign daily into channel daily
    fact_channel_daily = (
        fact_campaign_daily
        .groupby(["date", "channel"], as_index=False)
        .agg(
            total_spend=("spend", "sum"),
            total_impressions=("impressions", "sum"),
            total_clicks=("clicks", "sum"),
            total_sessions=("attributed_sessions", "sum"),
            total_orders=("attributed_orders", "sum"),
            total_revenue=("attributed_revenue", "sum"),
        )
    )

    # Convert date
    fact_channel_daily["date"] = pd.to_datetime(
        fact_channel_daily["date"], errors="coerce"
    )

    # Date features
    fact_channel_daily = fact_channel_daily.sort_values("date")
    fact_channel_daily["day_of_week"] = fact_channel_daily["date"].dt.dayofweek
    fact_channel_daily["week_index"] = (
        fact_channel_daily["date"].rank(method="dense").astype(int)
    )

    # Simple promo_flag based on revenue spikes
    rev_mean = fact_channel_daily["total_revenue"].mean()
    rev_std = fact_channel_daily["total_revenue"].std()
    fact_channel_daily["promo_flag"] = (
        fact_channel_daily["total_revenue"] > (rev_mean + rev_std)
    ).astype(int)

    return fact_channel_daily


def run_etl():
    """Run full ETL and write curated fact tables to /data."""
    users, campaigns, sessions, orders, ad_spend, order_items, products = load_raw_data()

    fact_sessions = build_fact_sessions(users, sessions, orders)
    fact_campaign_daily = build_fact_campaign_daily(
        fact_sessions, ad_spend, campaigns
    )
    fact_channel_daily = build_fact_channel_daily(fact_campaign_daily)

    fact_sessions.to_csv(os.path.join(DATA_PATH, "fact_sessions.csv"), index=False)
    fact_campaign_daily.to_csv(
        os.path.join(DATA_PATH, "fact_campaign_daily.csv"), index=False
    )
    fact_channel_daily.to_csv(
        os.path.join(DATA_PATH, "fact_channel_daily.csv"), index=False
    )

    print("ETL complete. Files written to:", DATA_PATH)


if __name__ == "__main__":
    run_etl()