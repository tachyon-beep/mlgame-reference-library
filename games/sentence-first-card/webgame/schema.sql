CREATE TABLE accounts(
  id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  salt BLOB NOT NULL, password_hash BLOB NOT NULL
);
CREATE TABLE sessions(
  token_hash BLOB PRIMARY KEY, account INTEGER NOT NULL REFERENCES accounts, expires INTEGER NOT NULL
);
CREATE INDEX sessions_expiry ON sessions(expires);
CREATE TABLE matches(
  id TEXT PRIMARY KEY, invite TEXT UNIQUE, status TEXT NOT NULL CHECK(status IN ('waiting','active','finished')),
  alice_version TEXT NOT NULL, docket_version TEXT NOT NULL, content_hash TEXT NOT NULL,
  engine_build TEXT NOT NULL, seed INTEGER NOT NULL, revision INTEGER NOT NULL DEFAULT 0,
  snapshot TEXT, created TEXT NOT NULL, updated TEXT NOT NULL
);
CREATE TABLE seats(
  match_id TEXT NOT NULL REFERENCES matches, role TEXT NOT NULL CHECK(role IN ('alice','wonderland')),
  account INTEGER NOT NULL REFERENCES accounts, consent_at TEXT NOT NULL,
  PRIMARY KEY(match_id,role), UNIQUE(match_id,account)
);
CREATE INDEX seats_by_account ON seats(account,match_id);
CREATE TABLE commands(
  match_id TEXT NOT NULL REFERENCES matches, revision INTEGER NOT NULL, role TEXT NOT NULL,
  command_id TEXT NOT NULL, action TEXT NOT NULL, expected_revision INTEGER NOT NULL,
  chapter INTEGER NOT NULL, phase TEXT NOT NULL, received TEXT NOT NULL, state_hash TEXT NOT NULL,
  PRIMARY KEY(match_id,revision), UNIQUE(match_id,role,command_id)
);
CREATE TABLE events(
  match_id TEXT NOT NULL REFERENCES matches, seq INTEGER NOT NULL, revision INTEGER NOT NULL,
  visibility TEXT NOT NULL, chapter INTEGER NOT NULL, phase TEXT NOT NULL, kind TEXT NOT NULL,
  message TEXT NOT NULL, data TEXT NOT NULL, recorded TEXT NOT NULL,
  PRIMARY KEY(match_id,seq)
);
CREATE TABLE notes(
  id INTEGER PRIMARY KEY, match_id TEXT NOT NULL REFERENCES matches, role TEXT NOT NULL,
  message TEXT NOT NULL, recorded TEXT NOT NULL
);
CREATE INDEX notes_by_match ON notes(match_id,id);
PRAGMA user_version=1;
