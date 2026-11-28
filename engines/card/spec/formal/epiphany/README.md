# Epiphany Analytica's later installation

Epiphany Analytica's paid ability looks at the top three cards of R&D, then permits one installation from those cards. The bounded case starts from a prepared payment premise of three clicks reduced to two and one hosted power counter reduced to zero. Both prepared decks have the same public size, starting Corp action window, and first declaration with no selected card. The first instruction grants the Corp permission to inspect the three object IDs in the actual deck prefix. The Runner receives no such permission. The paid instruction boundary must pass its checkpoint before the optional installation can announce a card. [Pinned card record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/epiphany_analytica_nations_undivided.json)

| Prepared R&D from top to bottom | Objects eligible for instruction 2 |
|---|---|
| Project Beale, Hedge Fund, Red Herrings, PAD Campaign | Project Beale or Red Herrings |
| Project Beale, Hedge Fund, PAD Campaign, Red Herrings | Project Beale or PAD Campaign |

The Corp may decline on either order. The agenda and asset can enter the fresh remote's root. The upgrade can enter the root of any central server or the fresh remote. The model checks that installation retires the source deck object ID, preserves the selected physical card in its fresh object, and removes exactly the selected occurrence from the deck without disturbing its other cards. The arrival is facedown and unrezzed. The install event and returned install frame carry the new object ID, and the paid ability returns to its original action caller, which closes.

The fixture consumes a scoped look execution receipt with the identity's pinned record digest. Section 9 verifies the look grant, target receipt, instruction entry, checkpoint and caller return. Section 8 verifies installation staging, destination legality, the empty like-trashing step, cost barrier, installation, verification and caller return. Card-text normalization, trigger-cost execution, effect discovery, external reactions, and the broader observation model are outside this prepared case. Card metadata here covers only the fields needed for these operations. With zero protecting ice in the initial position and no ice in either cohort, position selection and ice install costs are outside the bound.

## TLC evidence

The baseline generated 69 states, with 58 distinct states at depth 12, and checked return on all fair paths. The two negative controls check an early first-instruction announcement and a second-instruction choice from outside the granted prefix. Four endpoint controls witness decline, a Beale installation in the new remote, a Red Herrings installation in HQ, and a PAD Campaign installation in the new remote.

## Replay

Use Java and the pinned TLC jar. Set RECOVERED_SPEC and TLC_JAR to absolute paths and run from the repository root. The pinned recovery needs the shared scratch-only Section 1 parser correction.

~~~sh
case_dir="$PWD/spec/formal/epiphany"
scratch=$(mktemp -d)
cp "$RECOVERED_SPEC"/Section*.tla "$scratch/"
cp "$TLC_JAR" "$scratch/tla2tools.jar"
cp "$case_dir"/*.tla "$case_dir"/*.cfg "$scratch/"
(
  cd "$scratch" || exit 1
  sha256sum -c "$case_dir/inputs.sha256" || exit 1
  patch -p0 < "$case_dir/../nested-branches/recovered-section1-sany.patch" || exit 1
  for cfg in EpiphanyMC EarlyTarget FourthCard Decline Agenda Upgrade Asset; do
    java -Xss16m -Xmx1g -jar tla2tools.jar -noGenerateSpecTE -workers 1 -seed 1 -fp 0 \
      -metadir "states-$cfg" -config "$cfg.cfg" EpiphanyMC
  done
)
~~~

The card-source digest list covers the raw files under v2/cards at the pinned revision. The complete archive SHA-256 is 4b9c1d8c6fd54ffc579e3c4e752e965d0fdaa29a64c8ca7739464bdca0816894.
