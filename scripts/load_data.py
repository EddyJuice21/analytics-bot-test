import asyncio
import json
import os
from datetime import datetime, timezone
import asyncpg
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE_DIR, "data", "videos.json")

DB_DSN = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        dt = datetime.fromisoformat(date_str)
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    except ValueError:
        return None

async def load_json_to_db():
    print(f"🔌 Подключаемся к БД: {DB_DSN}")
    conn = await asyncpg.connect(DB_DSN, ssl="disable")

    try:
        print(f"📂 Читаем файл: {JSON_PATH}")
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        videos_batch = []
        snapshots_batch = []

        print("🔄 Подготовка данных...")
        for v in data["videos"]:
            created_at_dt = parse_date(v.get("video_created_at"))
            db_created_at = parse_date(v.get("created_at")) or datetime.utcnow()

            video_tuple = (
                v.get("id"),
                v.get("creator_id"),
                created_at_dt,
                v.get("views_count", 0),
                v.get("likes_count", 0),
                v.get("comments_count", 0),
                0
            )
            videos_batch.append(video_tuple)

            for s in v.get("snapshots", []):
                created_dt = parse_date(s.get("created_at"))
                if not created_dt:
                    continue

                snapshot_tuple = (
                    s.get("id"),
                    v.get("id"),
                    s.get("views_count", 0),
                    s.get("likes_count", 0),
                    s.get("comments_count", 0),
                    s.get("delta_views_count", 0),
                    s.get("delta_likes_count", 0),
                    s.get("delta_comments_count", 0),
                    s.get("delta_reports_count", 0),
                    created_dt.date(),
                    created_dt
                )
                snapshots_batch.append(snapshot_tuple)

        print(f"🚀 Начинаем загрузку: {len(videos_batch)} видео, {len(snapshots_batch)} снапшотов.")

        await conn.executemany("""
            INSERT INTO videos (id, creator_id, created_at, views_count, likes_count, comments_count, shares_count)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            ON CONFLICT (id) DO NOTHING
        """, videos_batch)

        await conn.executemany("""
            INSERT INTO video_snapshots (
                id, video_id, 
                views_count, likes_count, comments_count, 
                delta_views_count, delta_likes_count, delta_comments_count, delta_reports_count,
                snapshot_date, created_at
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            ON CONFLICT (id) DO NOTHING
        """, snapshots_batch)

        print("✅ Успешно загружено!")

    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await conn.close()


if __name__ == "__main__":
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(load_json_to_db())