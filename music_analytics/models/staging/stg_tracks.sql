select
    fetched_date,
    rank,
    track_name,
    artist_name,
    listeners,
    duration_sec,
    url
from {{ ref('raw_lastfm_tracks') }}
