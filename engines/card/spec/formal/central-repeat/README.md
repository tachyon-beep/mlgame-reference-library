# Repeated R&D breaches during one run

`CentralRepeatMC` starts at a prepared Runner action phase. R&D has Shiro outside Hudson 1.0, both rezzed, and an empty root. The Corp is Seidr Laboratories and has one credit and one faceup Hedge Fund in Archives. The Runner has four clicks, five credits and an installed Psych Mike. This is the first successful R&D run ending this turn on every successful branch. The three cards at the top of R&D are a different Hedge Fund, Beanstalk Royalties and IPO. All four operations lack access abilities and a trash cost. The supplied board leaves admission, installation, rez history and the rest of the decks outside the bound. [Position and first observations](EXPECTATIONS.md)

The live path pays the basic run click before formal initiation. Shiro's first subroutine moves the three R&D objects through a private arrangement and permits all six orderings. Shiro's second subroutine presents a credit payment and the option to allow its own R&D breach with the root excluded. Each actual access records a unique occurrence in its breach and exposes the operation only to the Runner. The first breach returns to Shiro's own subroutine before the Runner can pass the ice. The rules breach at success is its sibling with a fresh candidate memory and one deck choice. Both return through the original run to the basic action. [v26.03 §§6.9, 7.2, 7.4 and 8.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

At Hudson, the Runner may pass or lose a click to break a subroutine. Seidr's first qualifying click event opens its optional choice at the paid ability's cost checkpoint. After Seidr places or declines the visible Archives card, the Runner chooses an unbroken subroutine to break. A second break consumes another click without opening Seidr again. The remaining subroutines both apply the same run restriction. The Runner can also jack out after passing either ice. Psych Mike can be used or declined after a successful run ends. Its credit gain counts actual access occurrences, including two to the same physical object in the publisher's unrestricted comparison. [Pinned verified Psych Mike ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/psych_mike.json)

## Second-breach interpretation matrix

The model varies Hudson's run-wide reading and the initial R&D presentation reading independently. A denotes the unchanged object accessed during Shiro. B denotes the newly minted deck object corresponding to the publicly moved Archives copy. For the reference arrangement both are Hedge Fund.

| Second-breach board | Hudson reading | Initial deck reading | Offered card | Psych Mike gain when used |
|---|---|---|---|---:|
| B above A | Event cap | Top only | None | 1 |
| B above A | Event cap | First eligible | None | 1 |
| B above A | Other objects prohibited | Top only | None | 1 |
| B above A | Other objects prohibited | First eligible | A | 2 |
| A stays on top | Event cap | Either | None | 1 |
| A stays on top | Other objects prohibited | Either | A | 2 |
| Both broken, A stays on top | No restriction | Either | A | 2 |
| Both broken, B above A | No restriction | Either | B | 2 |

Both seats see the credit total change if Psych Mike is used. The Runner selects `NextDeckCard` with no object ID, title or depth in the option. The Corp has a private arrangement view and receives no look grant from the Runner's access. The faceup Archives movement can be remembered publicly. The actual access still discloses only the chosen operation's face to the Runner. Choosing a card, recording that it was accessed and showing its face are distinct transitions. [F-022 source question](../DECK-TOP-ELIGIBILITY.md)

The recovered candidate relation scans for the first permitted object. The strict-initial fixture derives a separate first menu at §7.5.4 and permits its empty-menu transition locally. Once a selection has happened, the ordinary one-card quota and recovered repeat checks apply. The two local premises preserve the unsettled F-022 alternatives. The installed-resource activation, first-in-turn tests and card-specific effect bodies are local projections of the four pinned cards. The normal checkpoint inputs exclude unrelated pending card abilities. Shiro's root restriction is modeled on an empty-root board. Extending it to concurrent root arrivals, access-changing card effects or multiple runs this turn requires a larger model.

## Replay and receipts

```sh
python spec/formal/central-repeat/check_central_repeat.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The checked run used TLC build `bc1b506` with two workers, seed 1 and fingerprint index 0. It generated 10,128 states, found 8,736 distinct states, reached depth 49 and emptied the queue. The configuration checks physical inventory, caller and access sequencing, seat observations, and eventual return to the basic action. The replay verifies its SHA-256 manifest before starting. Eleven intentional invariant failures witness the four interpretation pairs, both no-insertion readings, ordinary same-object and different-object controls, Shiro payment, jack-out, and declining Psych Mike. Five scratch mutations check the distinct failures of unconditional promotion, discarding same-object permission, omitting the Shiro breach return, leaking the accessed face to the Corp and counting distinct objects for Psych Mike.

The card input was checked against English publisher data at revision `92d6c9a4194844c77efdc3e1080ca7c76c23592b`. Git blob IDs below distinguish the exact text and ruling rows from other printings.

| Source | Git blob |
|---|---|
| [Shiro](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/shiro.json) | `1ca42dfda3ede3fff0879f3c6d000caba062b340` |
| [Hudson 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hudson_1_0.json) | `7af57bc28e2e7146f5f89cf5ecdcc1de67e1afaa` |
| [Seidr Laboratories](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/seidr_laboratories_destiny_defined.json) | `7d9eed1d96a58993c3db6a6a15da78e73e015aa0` |
| [Psych Mike](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/psych_mike.json) | `b54d96f49a8c663b0ee15033e7f5e327a5f19320` |
| [Verified Psych Mike ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/psych_mike.json) | `7533fa9a63944471fa52e48d68ddf318b391cadc` |
