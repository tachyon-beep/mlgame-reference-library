ALTER TABLE matches ADD COLUMN open_placement INTEGER NOT NULL DEFAULT 0 CHECK(open_placement IN (0,1));
PRAGMA user_version=5;
