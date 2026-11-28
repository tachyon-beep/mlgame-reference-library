# Decoy, Thunder Art Gallery, and the interrupt menu

The Corp plays Big Brother on a prepared board where the Runner already has one tag from an earlier turn. Big Brother’s two new tags form the first would-take-tags event this turn. The Runner has an installed Decoy and Thunder Art Gallery, with a second physical Decoy and No One Home in grip. The interrupt opens with Decoy available and an empty pending conditional set. [Big Brother](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/big_brother.json) · [Comprehensive Rules v26.03, §9.9.4c–d](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The Runner may pass or trash Decoy. Its physical card moves to a fresh heap object as the paid trigger cost. After the cost checkpoint, the effect lowers the imminent tag count from two to one and emits the first avoidance observation. That observation opens Thunder Art Gallery’s reaction above the still-busy interrupt option. The Runner can decline the trigger, decline its install, or install either card from grip. The install records a fresh object and an explicit zero-credit payment after the one-credit reduction. The reaction and install return before Decoy’s original option finishes and Runner priority resumes in the same interrupt window. [Decoy](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/decoy.json) · [Thunder Art Gallery](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/thunder_art_gallery.json)

| Gallery outcome | Menu when Runner priority resumes | Tags added if the Runner passes |
| --- | --- | ---: |
| Trigger or install declined | Pass | 1 |
| Decoy installed | Pass or trash the newly installed Decoy | 1 |
| No One Home installed | Pass. Its interrupt matches the imminent tags but never became pending. | 1 |

Using the new Decoy prevents the final tag and trashes that second physical card. It does not trigger Gallery again. Skipping the first Decoy adds two tags. The original tag remains in every branch, and Big Brother returns normally after the final tag mint or omission. [No One Home](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/no_one_home.json)

## Bounds and replay

The single prepared board supplies installation and previous-turn tag history. The check executes one Big Brother play, one interrupt opening, up to two Decoy payments, one optional Gallery reaction and at most one install. Other reactions and interrupt sources are outside its bound. No One Home’s trace lies beyond the menu check. The checker exercises typed priority, the paid trigger and return, the positive prevention observation, actual install, and final tag mint. It uses local source-specific menu projections with independent expected menus.

Both controls fail only after the Runner’s new priority checkpoint in the original window. One suppresses the new Decoy by using the paid opening snapshot. The other offers the newly installed No One Home as if it had become pending.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| DecoyGalleryMC | 0 | 89 | 74 | 0 | 32 |
| FreezePaid | 12 | 56 | 49 | 3 | 22 |
| RetroactiveConditional | 12 | 57 | 50 | 3 | 22 |

Copy the modules listed in the [receipt](receipt.json) into a clean directory. Run the command from the receipt with the chosen configuration. It records six terminal witnesses, the first bad menu in each control, and the pinned source, configuration and log hashes.
