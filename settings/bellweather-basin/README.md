# Bellweather Basin

The setting of *The One Who Stayed*, kept apart from any game's rules. Games set here: [games/tows-card/](../../games/tows-card/README.md) (the card game) and [games/tows-skirmish/](../../games/tows-skirmish/main-street-mockup.md) (*Main Street*, a mock-up on the skirmish engine).

| Path | What it is | Canon? |
|---|---|---|
| `setting-bible.md` (on the `rc2` branch) | The Basin setting bible: the one setting manuscript (John's decision, 28 November 2026). It is generated from the card game's Lore Guide by `games/tows-card/rc2/tools/split_lore.py` on the `rc2` branch; the rc2 copy of this README says how it is maintained. It is not on `main` until rc2 merges. | **Yes** |
| [primer.md](primer.md) | The short Basin primer, written in the skirmish engine's repository (necro) as `basin-bible.md`. Retired on 28 November 2026: it now only points at the bible. Its last full text is in its history (`git log --follow -p -- settings/bellweather-basin/primer.md`). It is not the bible. | No |
| [proposals/](proposals/) | Proposals and working notes against the bible, from necro with their history: [basin-expansion-proposal.md](proposals/basin-expansion-proposal.md) (proposed additions to the setting, draft 3; nothing in it is true of the Basin until John accepts it and the setting's owner lane writes it into the bible) and [basin-bible-notes.md](proposals/basin-bible-notes.md) (the primer's provenance and handoff notes, superseded). | No |

How a setting grows is set out in [ADR-0003](../../docs/adr/ADR-0003-growing-a-setting.md).
