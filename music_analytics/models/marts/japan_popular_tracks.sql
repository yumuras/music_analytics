{{
    config(
        materialized='incremental',
        unique_key=['fetched_date', 'rank']
    )
}}

with idol_tags as (
    select distinct artist_name
    from {{ ref('raw_lastfm_artist_tags') }}
    where
        tag in (
            'idol', 'j-idol', 'idol group',
            'jpop idol', 'kpop', 'k-pop'
        )
    {% if is_incremental() %}
        and fetched_date = current_date
    {% endif %}
),

japanese_artists as (
    select distinct artist_name
    from {{ ref('stg_tracks') }}
    where regexp_matches(artist_name, '[\p{Hiragana}\p{Katakana}\p{Han}]')
    {% if is_incremental() %}
        and fetched_date = current_date
    {% endif %}
),

filtered as (
    select
        t.fetched_date,
        row_number() over (partition by t.fetched_date order by t.listeners desc) as rank,
        t.track_name,
        t.artist_name,
        t.listeners,
        t.duration_sec,
        t.url
    from {{ ref('stg_tracks') }} t
    inner join japanese_artists ja using (artist_name)
    left join idol_tags it using (artist_name)
    where it.artist_name is null
    {% if is_incremental() %}
        and t.fetched_date = current_date
    {% endif %}
)

select * from filtered
where rank <= 100
