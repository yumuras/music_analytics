import os
import requests
import pandas as pd
from datetime import date


def model(dbt, session):
    dbt.config(materialized="incremental", unique_key=["fetched_date", "rank"])

    api_key = os.environ["LASTFM_API_KEY"]
    today = date.today()
    tracks = []

    for page in range(1, 11):  # 50件×10ページ = 最大500件
        res = requests.get(
            "http://ws.audioscrobbler.com/2.0/",
            params={
                "method": "geo.gettoptracks",
                "country": "japan",
                "api_key": api_key,
                "format": "json",
                "limit": 50,
                "page": page,
            },
        )
        items = res.json()["tracks"]["track"]
        for t in items:
            tracks.append(
                {
                    "fetched_date": today,
                    "rank": int(t["@attr"]["rank"]) + 1,
                    "track_name": t["name"],
                    "artist_name": t["artist"]["name"],
                    "listeners": int(t["listeners"]),
                    "duration_sec": int(t["duration"]),
                    "url": t["url"],
                }
            )

    return pd.DataFrame(tracks)
