-- The number of live Doors chosen at table creation (Docket OB-10, VA-02).
-- Tables made before the choice existed played five.
ALTER TABLE matches ADD COLUMN live_doors INTEGER NOT NULL DEFAULT 5;
PRAGMA user_version=7;
