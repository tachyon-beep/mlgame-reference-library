# Full-rules admission for printed influence limits

[Admission adapter](PrintedAdmission.tla) · [Named physical decks](decks.json) · [Fixture](PrintedAdmissionMC.tla) · [Configuration](PrintedAdmissionMC.cfg) · [Receipt](receipt.json)

F-015 has two real infinity witnesses. Ampère is a neutral Corp identity with a printed 45-card minimum and ∞ influence. Nova is a neutral Runner with a printed minimum of 40 and ∞ influence. The Professor is a Shaper identity with minimum 45 and finite limit **1**, with an exception for the first copy of each program. The pinned card data stores `null` for Ampère, Nova and the starter-only Catalyst. The publisher’s Catalyst face omits the deckbuilding boxes. Admission requires verified face context to distinguish those inputs. [F-015](../../coverage/UPSTREAM-FEEDBACK.md#f-015--neutral-identities-and-an-unbounded-influence-limit) · [Ampère front](https://nullsignal.games/wp-content/uploads/2022/11/33128-oemignskk7.png) · [Nova front](https://nullsignal.games/wp-content/uploads/2022/11/33093-49jue3kngz.png) · [Catalyst front, p. 10](https://access.nullsignal.games/Gateway/English/English/SystemGatewayEnglish-A4%20Printable%20Sheets%201x.pdf#page=10) · [Professor card record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/the_professor_keeper_of_knowledge.json)

## Checked admission

| Identity | Assembled deck and result |
|---|---|
| Ampère | 45 unique names, 20 agenda points and 84 ordinary influence, including zero-influence Hedge Fund and four-influence Biotic Labor. The list has two different agendas from each of the four Corp factions. Its identity policy authorizes these agendas and preserves the singleton, minimum, point range and other eligibility checks. |
| Nova | 40 unique names and 90 ordinary influence. The neutral affiliation and unbounded cap both survive the physical-inventory admission gate. The singleton rule still applies. |
| The Professor | 45 cards. Corroder contributes two to the undiscounted total of three. Its first-copy program discount leaves one for Tread Lightly, exactly at the printed limit. Adding Wildcat Strike makes the charged total two. Replacing an in-faction card with a second physical Corroder makes it three. Both variants reject. |
| The Catalyst | The publisher’s starter front has absent fields. The pinned record’s minimum describes the starter setup. Full-rules admission rejects the starter-only identity. Separate controls reject a synthetic literal dash and a missing limit. A numeric zero remains a recognized finite cap and rejects a deck costing one. |

The wrapper preserves recovered Equipment’s seat, inventory, marker access, format and extras checks, and delegates card-text exceptions through its existing identity policy parameter. Its projection into the recovered numeric interface uses a placeholder zero for nonnumeric caps. The explicit `Infinity` tag remains authoritative in the identity policy. Neutral remains an affiliation marker. Out-of-faction cards still need import permission. The explicit Ampère override is scoped to the authorized faction agendas. The unmodified Section 2 comparator rejects the neutral identities under its standard faction check. Representing the unavailable numeric part as absent also fails its required-number check. The recovered deck checks separately reject the zero-cap projection and unauthorized faction agendas.

The assembled full-deck cases are Ampère against Nova and Ampère against the Professor. Each admits and creates a setup board with the same physical decks, selected identities and extras. Further negative fixtures isolate the third same-faction agenda while keeping 20 points, a repeated name on fresh physical IDs, a duplicate physical ID, an out-of-faction nonagenda with a synthetic missing bar, insufficient minimum, insufficient agenda points, invalid side affiliation, missing marker access and format rejection.

**Release assumptions.** These are casual full-rules decks assembled from the pinned historical corpus. The admitted cases assume access to the stated cards and markers and supply a permissive casual format policy. Deck membership in current organized formats, rotation, bans and game play after setup entry have separate obligations. The physical identity and printed-kind tags used here are supplied by the pinned fixture manifest. A general importer needs an authoritative mapping from a specific printing to each influence symbol and card-text rule. Advanced deckbuilding cases such as alliance cost changes need their own policy. The dash is a synthetic input case. The actual Catalyst witness supplies the absent-field case. [Pinned card archive revision](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b)

## Reproduction

To regenerate the bounded card data from the pinned archive, run:

~~~sh
python build_fixtures.py netrunner-cards-json-92d6c9a4194844c77efdc3e1080ca7c76c23592b.tar.gz \
  --output PinnedDecks.tla --source-hashes card-source-sha256.json
~~~

Copy the module basenames and configuration listed in the [receipt](receipt.json) into a fresh scratch directory. The Section modules come from the [verified recovery](../../coverage/RECOVERY-ASSESSMENT.md). The card-source manifest hashes every selected record in the archive.

~~~sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump PrintedAdmissionMC-states \
  -config PrintedAdmissionMC.cfg PrintedAdmissionMC
~~~

The baseline checked 18 candidate pairs and reached setup entry for the two admitted pairs. TLC generated 40 states, found 20 distinct at depth two, and completed with an empty queue. The fault control sets only `InfinityAsZero = TRUE` in a second scratch configuration. It preserves printed metadata and substitutes numeric zero at the admission boundary. `AdmissionAgrees` fails for Ampère against Nova before a setup board is produced. TLC returned exit 12.
