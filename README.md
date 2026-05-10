# music_analytics

Last.fm APIから日本の音楽チャートデータを取得し、アイドル系を除外した人気トラックランキングを日次で蓄積・分析するパイプラインです。

## アーキテクチャ

```
Last.fm API
    │
    ├── geo.gettoptracks  ──→  raw_lastfm_tracks   (Python model)
    └── artist.getTopTags ──→  raw_lastfm_artist_tags (Python model)
                                        │
                               stg_tracks (SQL view)
                                        │
                          japan_popular_tracks (SQL table)
                          ・日本語名アーティストに絞込
                          ・アイドル系タグを除外
                          ・リスナー数順 top 100
                          ・日付ごとに蓄積 (incremental)
```

**ストレージ：** DuckDB（`music_analytics/dev.duckdb`）  
**スケジューラー：** Prefect Cloud

## セットアップ

### 前提条件

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- [Last.fm APIキー](https://www.last.fm/api/account/create)
- [Prefect Cloudアカウント](https://app.prefect.cloud)（定期実行する場合）

### インストール

```bash
git clone <repository-url>
cd music_analytics
uv sync --group dev
```

### 環境変数

```bash
cp music_analytics/.env.example music_analytics/.env
# LASTFM_API_KEY を設定
```

`music_analytics/.env`:

```
LASTFM_API_KEY=your_api_key_here
```

## 使い方

### 手動実行

```bash
cd music_analytics
uv run --env-file .env dbt run
```

初回以降は差分のみ追記（incremental）されます。全件再取得したい場合：

```bash
uv run --env-file .env dbt run --full-refresh
```

### 結果の確認

```bash
uv run python -c "
import duckdb
con = duckdb.connect('music_analytics/dev.duckdb')
print(con.sql('SELECT fetched_date, rank, track_name, artist_name, listeners FROM japan_popular_tracks ORDER BY fetched_date DESC, rank LIMIT 20').df())
"
```

### テスト

```bash
cd music_analytics
uv run --env-file .env dbt test
```

## 定期実行（Prefect Cloud）

```bash
# Prefect Cloud にログイン
uv run prefect cloud login

# フローを起動（毎日 9:00 JST に自動実行）
uv run python flows/music_analytics.py
```

プロセスが起動している間、Prefect Cloud のスケジュールに従って自動実行されます。  
実行履歴・ログは [app.prefect.cloud](https://app.prefect.cloud) で確認できます。

## 蓄積データの活用例

```sql
-- 週間ランク変動
SELECT
    a.track_name,
    a.artist_name,
    a.rank        AS rank_today,
    b.rank        AS rank_last_week,
    b.rank - a.rank AS rank_change
FROM japan_popular_tracks a
JOIN japan_popular_tracks b USING (track_name)
WHERE a.fetched_date = current_date
  AND b.fetched_date = current_date - INTERVAL 7 DAYS
ORDER BY rank_change DESC;
```

## 開発

### フォーマット

```bash
uv run ruff format .                              # Python
uv run sqlfluff format music_analytics/models    # SQL
```

PR・mainへのpushで GitHub Actions によりフォーマットチェックが自動実行されます。

## 技術スタック

| 役割 | ツール |
|---|---|
| データ変換 | [dbt-core](https://docs.getdbt.com/) + [dbt-duckdb](https://github.com/duckdb/dbt-duckdb) |
| ストレージ | [DuckDB](https://duckdb.org/) |
| スケジューリング | [Prefect Cloud](https://www.prefect.io/) |
| パッケージ管理 | [uv](https://docs.astral.sh/uv/) |
| Python フォーマット | [ruff](https://docs.astral.sh/ruff/) |
| SQL フォーマット | [sqlfluff](https://sqlfluff.com/) |
