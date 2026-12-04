-- Opaque study codes let analysts compare a returning pair after swapping seats.
CREATE TABLE participants(
  account INTEGER PRIMARY KEY REFERENCES accounts,
  study_code TEXT NOT NULL UNIQUE DEFAULT (lower(hex(randomblob(12))))
);
INSERT INTO participants(account) SELECT id FROM accounts;
PRAGMA user_version=2;
