ALTER TABLE notes ADD COLUMN revision INTEGER;
UPDATE notes SET revision=(SELECT revision FROM matches WHERE matches.id=notes.match_id);
PRAGMA user_version=3;
