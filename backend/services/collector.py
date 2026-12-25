import argparse
import time

from config import settings
from database.connection import SessionLocal
from services import coingecko, storage
from services.cleaning import check_coin, clean_history
from services.http_client import ApiError
from services.market_service import get_market


def collect_snapshot():
    market = get_market()
    if market.is_stale:
        print("Data is stale, not saved")
        return []
    with SessionLocal.begin() as session:  # all or nothing
        storage.save_market(session, market)
        for coin in market.coins:
            storage.log_issues(session, coin.coin_id, check_coin(coin))
    print(f"Snapshot saved: {len(market.coins)} coins")
    return market.coins


def backfill(coins, days=365):
    for coin in coins:
        try:
            df, issues = clean_history(coingecko.fetch_history(coin.coin_id, days))
            with SessionLocal.begin() as session:
                storage.save_history(session, coin.coin_id, df)
                storage.log_issues(session, coin.coin_id, issues)
            print(f"{coin.name}: {len(df)} days, {len(issues)} issues")
        except ApiError as error:
            print(f"{coin.name}: failed ({error})")
        time.sleep(3)  # be gentle with the API


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--backfill", action="store_true")
    parser.add_argument("--loop", action="store_true")
    args = parser.parse_args()

    coins = collect_snapshot()
    if args.backfill:
        backfill(coins)
    while args.loop:  # stop with Ctrl+C
        time.sleep(settings.refresh_interval_seconds)
        try:
            collect_snapshot()
        except ApiError as error:
            print(f"Skipped: {error}")