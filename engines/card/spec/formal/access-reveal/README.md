# Snare! reveals its front throughout R&D access

The prepared board has an unprotected R&D with an empty root, two physical copies of Snare!, and one Hedge Fund. Any of the three can start on top. The Runner makes and continues a basic run, then chooses the single opaque `NextDeckCard` option. Both seat projections have the same deck count and information before selection across the different orders. Selecting the option establishes the hidden object internally. The front can be inspected only after actual access begins. [v26.03 §§1.21.7, 7.2, 7.3.1a and 7.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| First card and follow-up | Live access | At access return |
|---|---|---|
| Snare!, leave it in R&D | Automatically reveal its front to both seats. The grant names this run, breach, access, object, physical card ID and location. | The access grant expires. The surviving deck object remains visible to the Runner through the active breach under §7.3.1a. |
| Snare!, trash it | Both seats can see its front throughout the access reactions and mid-access cost check. Its deck orientation remains absent. | Moving the selected card ends access. The fresh Archives incarnation is public by faceup zone visibility. It has no inherited access grant. |
| Hedge Fund, use Imp | Only the Runner can inspect its front during access and after paying Imp's hosted counter. | The Corp first sees the card in faceup Archives under its fresh object ID. |
| Hedge Fund, leave it in R&D | Only the Runner can inspect its front during access. | The Runner has remaining-breach look permission on that same object. No public Archives disclosure occurs. |

A second copy with the same title cannot obtain the first copy's grant. The model also rejects records with the wrong access ID or location. Prior public observation of Snare!'s title remains distinct from new permission to inspect it after the access. The model preserves the reveal event as history and derives the live projection anew. [Pinned Snare!](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/snare.json) · [Pinned Imp](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/imp.json) · [Pinned Hedge Fund](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hedge_fund.json)

## Printed abilities and scope

Snare!'s static reveal is independent of whether the Corp can afford or elects to pay for its conditional access ability. With four credits the Corp can pass or spend four. With three credits it can only pass. The paid option gives one tag and deals three net damage, in that order, using the current source. The prepared Runner grip has exactly three cards and the model resolves the full batch without flatline. The reveal persists during payment, tag, damage and mid-access stages. The Runner can decline, spend one of Imp's two hosted virus counters on either card, or pay Snare!'s separate zero-credit basic trash cost. Those choices start from the seat's own projected menu. [v26.03 §§4.4.6b–c, 7.1.5, 7.2 and 10.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The current pinned English sentence, the System Update 2021 form, and the older Core Set sentence produce the same static rule. The official Downfall release notes cite the older Snare! sentence by name and clarify that disclosure lasts for the whole access. Later text updates describe the wording change from “from” to “in” R&D. The lexical adapter recognizes these three exact clause forms, and all three use the current conditional damage text. The source-bound replay compares its two-line static predicate byte-for-byte with the recovered `Section1.tla` predicate. Full direct import of that recovered module hits an unrelated parser precedence error at its line 52, so the check uses the local projection. [Downfall release notes](https://nullsignal.games/products/Downfall/DFReleaseNotes/) · [Publisher card text update explanation](https://nullsignal.games/blog/card-text-updates-v1-3-released/) · [Official updated and earlier Snare! text](https://nullsignal.games/wp-content/uploads/2022/12/Null-Signal-Games-Netrunner-Card-Text-Updates-v22.12.pdf)

The fixture supplies the prior install and counters on Imp, the quiet grip, available credits, and otherwise quiet checkpoint and interrupt inputs. It follows the continued R&D run with one deck choice and the named paid and optional branches. This scope exercises public disclosure from real card text and trash movement, with no generic text parser or general visibility grant compiler claim.

## Replay

```sh
python spec/formal/access-reveal/check_access_reveal.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The SHA-256 manifest binds the fixture, unchanged local helpers, recovered sources and TLC build `bc1b506`. The baseline checks 18 initial positions, 732 generated states, 642 distinct states, depth 21 and an empty queue. Eight reachability probes cover paid and declined Snare!, unaffordability, separate physical copies, lexical forms, and ordinary private versus late public visibility. Six mutations check title leakage in the initial handle, premature or stale grants, binding the other physical copy, Corp inspection of Hedge Fund and dropping legacy recognition.

The English publisher revision is `92d6c9a4194844c77efdc3e1080ca7c76c23592b`. Snare!, Imp and Hedge Fund have Git blobs `14f2cc15d51f40f436c3c2c8509157714b48926a`, `6941ef7e80d5427f410c7eb2a0dadfd52ed554e5`, and `0ca3367adf3289b8e5a5db6af238d638096d6176`. Exact Snare! JSON SHA-256 `5d464423cc3231756253cb0de90fa2310d6cbbc4d2abc91d592720238b397888` matches the recovered damage source metadata.
