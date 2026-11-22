# Neutral rules wiki

Open [the rule library](index.html) directly in a browser. Browse five subjects or narrow the library by reviewed topic. The procedure feature filter finds records with an explicit decision, check or interpretation qualification. Each article’s experiment reference gives its stable mechanic ID, acting role, trigger and review disposition. These describe the corpus record and do not assert simulator support.

Select **Rules with play tables** to browse those entries, or search for a roll result, item or rule. Within an article, **Play tables** lists the values used by that procedure. Linked rule names open their own articles. Tables scroll horizontally on narrow screens.

All nonempty parameter sets in the reviewed mechanics registry have a reader view. For the six boxed setups, the reader gives a piece inventory. Exact placement still requires a separately available layout. The companion skill table links each D3 result to its skill rules.

The **At the table** guides group reviewed rules for turn sequence, ranged attacks and recovery. Open **Rules that cite this mechanic** on an article to inspect incoming links, including procedures in other subjects.

## Wiki software

This is a custom static wiki. A Python standard-library build embeds the reviewed data, CSS and vanilla JavaScript into one offline HTML file. Contributors edit the repository and rebuild the reader.

## Maintaining the page

Run `python3 rules/neutral/wiki/build.py` from the project root. Add `--check` to verify the saved page. All wiki-owned files live in this directory.

Every complete mechanic must match the digest of a passing expression review and have a completed mechanical review. The builder projects parameters into play values, translates encounter lookups into neutral names, and excludes private row positions, document references and traced map coordinates. It reads the neutral mechanics, audit ledger and skill-set lookup from the corpus.

The table digest pins the complete set of publishable table values. When a table changes, inspect the difference in projected keys and values against the prior wiki, including nested records and labels. Update the projection for any private fields. Only after that review, record the new digest returned by `parameters.table_digest` in `approved-tables.sha256` and rebuild. Both publication gates run before the page is replaced.

The reader also applies reviewed prose substitutions for document locators and four market item labels. Contract profiles have searchable H-codes shared by their titles and references. Stable mechanic IDs continue to identify articles. The source ambiguity marker remains visible wherever the original approval included a qualification.

`approved-reader-wording.sha256` pins both the input and output text of every affected field, by mechanic ID and field position. The projection rejects unrecognized locator wording. If a gate fails, compare the old and proposed readings, including exceptions, numeric thresholds, profile identities and disagreements, before accepting a new digest. The item aliases replace only selected item-name cells. The existing play-table gate still covers the full result.

The worked activation is linked from **At the table**. Its example record stores the observation, offered actions, selection, resolution and resulting state. The build checks the cited rule versions against the audit ledger so a rule edit prompts a review of the walkthrough.

The second worked example follows an ordinary ranged miss. **Replay recorded dice** checks the saved faces against the selected reviewed profile, then compares the result with the expected attack record. The JSON separates the pre-declaration observation from the eventual range measurement.

The third worked example follows a hit through immediate suppression, a wound, a failed ordinary save and reserve loss. Its replay checks the labelled dice and the intermediate and final results against the recorded expectations.
