-- Таблица для уникальных видео
CREATE TABLE IF NOT EXISTS videos (
    id TEXT PRIMARY KEY,
    title TEXT,
    url TEXT,
    creator_id TEXT NOT NULL,
    created_at TIMESTAMP,
    duration INT,

    -- Текущие метрики
    views_count INT DEFAULT 0,
    likes_count INT DEFAULT 0,
    comments_count INT DEFAULT 0,
    shares_count INT DEFAULT 0,

    -- Служебные поля
    db_created_at TIMESTAMP DEFAULT NOW(),
    db_updated_at TIMESTAMP DEFAULT NOW()
);

-- Индекс для ускорения поиска по автору
CREATE INDEX IF NOT EXISTS idx_videos_creator ON videos(creator_id);


-- Таблица истории изменений
CREATE TABLE IF NOT EXISTS video_snapshots (
    id SERIAL PRIMARY KEY,
    video_id TEXT NOT NULL REFERENCES videos(id) ON DELETE CASCADE,

    -- Метрики на момент снапшота
    views_count INT DEFAULT 0,
    likes_count INT DEFAULT 0,
    comments_count INT DEFAULT 0,
    shares_count INT DEFAULT 0,

    -- Разница с предыдущим снапшотом
    delta_views INT DEFAULT 0,
    delta_likes INT DEFAULT 0,
    delta_comments INT DEFAULT 0,
    delta_shares INT DEFAULT 0,

    snapshot_date DATE NOT NULL,          -- Дата снапшота
    created_at TIMESTAMP DEFAULT NOW()    -- Точное время записи
);

-- Индексы для снапшотов
CREATE INDEX IF NOT EXISTS idx_snapshots_video_id ON video_snapshots(video_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_date ON video_snapshots(snapshot_date);