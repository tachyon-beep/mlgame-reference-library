-- The Docket rules a table plays (FLOW-BACK F1, F3): '0002' for tables made at the
-- current candidate table from Docket 0002.20261205T0204Z (uncapped income, no bonus for an
-- invented rule). Tables made before the choice existed played the 0001 rules.
ALTER TABLE matches ADD COLUMN docket_rules TEXT NOT NULL DEFAULT '0001';
PRAGMA user_version=8;
