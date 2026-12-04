ALTER TABLE notes ADD COLUMN request_id TEXT;
CREATE UNIQUE INDEX notes_by_request ON notes(match_id,role,request_id)
    WHERE request_id IS NOT NULL;
PRAGMA user_version=4;
