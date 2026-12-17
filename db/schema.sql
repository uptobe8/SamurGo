PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS positions (
  id TEXT PRIMARY KEY,
  latitude REAL NOT NULL CHECK(latitude BETWEEN -90 AND 90),
  longitude REAL NOT NULL CHECK(longitude BETWEEN -180 AND 180),
  accuracy REAL NOT NULL CHECK(accuracy BETWEEN 0 AND 100000),
  altitude REAL, altitudeAccuracy REAL, speed REAL, heading REAL,
  timestamp INTEGER NOT NULL,
  source TEXT NOT NULL CHECK(source IN ('web','native')),
  quality TEXT NOT NULL CHECK(quality IN ('good','medium','low'))
);
CREATE INDEX IF NOT EXISTS idx_positions_timestamp ON positions(timestamp);

CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL);
