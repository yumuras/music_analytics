import os
import requests
import pandas as pd
from datetime import date


def model(dbt, session):
    dbt.config(materialized="incremental", unique_key=["fetched_date", "artist_name", "tag"])

    api_key = os.environ["LASTFM_API_KEY"]
    today = date.today()

    raw_tracks = dbt.ref("raw_lastfm_tracks")
    artists = raw_tracks.df()["artist_name"].unique()

    rows = []
    for artist in artists:
        res = requests.get(
            "http://ws.audioscrobbler.com/2.0/",
            params={
                "method": "artist.getTopTags",
                "artist": artist,
                "api_key": api_key,
                "format": "json",
            },
        )
        data = res.json()
        tags = data.get("toptags", {}).get("tag", [])
        for tag in tags[:5]:  # 上位5タグのみ
            rows.append(
                {
                    "fetched_date": today,
                    "artist_name": artist,
                    "tag": tag["name"].lower(),
                }
            )

    return pd.DataFrame(rows)
