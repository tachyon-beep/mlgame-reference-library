ALTER TABLE notes ADD COLUMN question_id TEXT;
ALTER TABLE notes ADD COLUMN context_revision INTEGER;
CREATE UNIQUE INDEX notes_by_question ON notes(match_id,role,question_id)
    WHERE question_id IS NOT NULL;
PRAGMA user_version=6;
