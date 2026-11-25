# Card types

The defender is the Corp and the attacker is the Runner. Use the card's type to find its ordinary destination and action. Then apply the card's own instructions and the relevant play or installation procedure. [Reading card characteristics](CARD-PARTS.md) · [Installation](INSTALLATION.md) · [Playing a card](PLAY-SEARCH-AND-SWAP.md)

| Type | Ordinary destination | What makes it active |
|---|---|---|
| Identity | Play area at setup | Start with one active identity per player. |
| Agenda | Remote root, then a score area if scored or stolen | Normally active in the defender's score area. |
| Asset | Remote root | Rez the installed asset. |
| Ice | Protecting a server | Rez the installed ice. |
| Operation | Play area during play | Play it and resolve its abilities. |
| Upgrade | Any server root | Rez the installed upgrade. |
| Event | Play area during play | Play it and resolve its abilities. |
| Hardware, program, resource | Attacker's play area, including any required host | Normally installed faceup and active. |

## Identities (§3.1.1–4)

Each player begins with exactly one active identity in play. Putting it there at setup never installs it. For a double-sided identity, select one side at a time; only the showing side can be active. The front supplies deckbuilding values. Only identities have a minimum deck size and an influence limit, both used during deckbuilding. Only an attacker identity supplies base link, including a possible zero. The defender identity physically represents the hand server (HQ).

## Agendas and assets (§§3.2–3.3)

**Agendas (§3.2.1–4).** Install an agenda in a remote root. A remote has room for one agenda or asset in total. Every installed agenda can be advanced. Only agendas have advancement requirements and agenda points. The advancement requirement is the minimum number of advancement counters needed to score it. Its agenda points count toward the total of whoever has it in their score area.

Agendas cannot be rezzed. Ordinarily their abilities operate in the defender's score area. An ability can specify that it operates in the attacker's score area. An agenda whose own text says to install it faceup has active abilities while installed. Merely turning another installed agenda faceup confers no such permission. A faceup installed agenda has neither rez status. Restrictions on scoring or stealing apply even while the agenda is inactive. [Agenda access and stealing](BREACH-AND-ACCESS.md)

**Assets (§3.3.1–4).** Install an asset facedown in a remote root, sharing the agenda-or-asset limit. It starts unrezzed and inactive. The defender may pay its rez cost in an eligible paid ability window to rez it. An attacker accessing it may pay its trash cost under §7.1.5. Lady Liberty is an asset with the region subtype and obeys both root limits.

## Ice (§3.4.1–7)

“Ice” and “piece of ice” refer to the same type. Only ice is installed protecting a server. Install it horizontally outside the chosen root. Its order matters. The innermost ice is closest to the server. Each ordinary install adds ice outermost, furthest from the server. Ice alone among defender cards has an inherent credit install cost. Count the other ice protecting that server when determining the cost under §8.5.

Install ice facedown and unrezzed. Its usual rez opportunity is the approach paid ability window for that particular ice (§6.9.2b). The defender pays its rez cost to activate it. Ice has strength and alone can have subroutines. Compare current ice strength with the icebreaker's current strength when interfacing. A run-duration effect modifying the encountered ice's strength in an encounter outside a run lasts for that encounter.

Some ice has a trash cost. The attacker may pay it during an eligible access. Installed ice is ordinarily encountered without being accessed. Encountering it supplies no opportunity to pay a printed trash cost. [Run timing](RUNS.md) · [Access decisions](BREACH-AND-ACCESS.md)

## Operations and events (§§3.5, 3.7)

Only operations on the defender side and events on the attacker side are played and have play costs. The play cost gives the credits that player pays. Playing the card activates its abilities. Once they fully resolve, trash the card unless an effect retains or moves it. Operations and events themselves cannot be installed. An operation with a trash cost also gives the attacker the ordinary paid trash option during an eligible access.

| Played card | What happens to its source |
|---|---|
| Condition operation or the condition event On the Lam | Its own ability converts it to a condition counter and installs it. A generic install instruction cannot perform this conversion. |
| Current operation | Retain it until another current of either side is played or the attacker steals an agenda. Trash it at the next checkpoint. |
| Current event | Retain it until another current of either side is played or the defender scores an agenda. Trash it at the next checkpoint. |
| Lockdown operation | Retain it until the defender's next turn begins. Trash it during the next checkpoint before triggering abilities marked pending at turn beginning. |

## Upgrades and regions (§3.6.1–5)

Install upgrades in any root. Only upgrades can be installed in a central root. Any number may share one server subject to individual restrictions. An upgrade starts facedown, unrezzed and inactive. The defender can rez it by paying its rez cost in an eligible paid ability window. The attacker may pay its trash cost during an eligible access.

A region declares a limit of one region per server. Count all non-ice regions installed or being installed in that root, including inactive ones. Cards within the central server itself do not occupy its root. When installing a new region there, the defender must trash the incumbent region. A move or swap that would leave two regions in a root is illegal. [Installation](INSTALLATION.md) · [Swapping cards](PLAY-SEARCH-AND-SWAP.md)

## Hardware and consoles (§3.8.1–5)

“Hardware” and “piece of hardware” refer to the same type. The attacker pays the install cost and installs it faceup and active in the play area. Hardware has no general installed-count limit.

Console hardware declares a limit of one per player. If one player controls multiple active installed consoles, keep the one that became active most recently and trash all the others at the checkpoint. This trash cannot be prevented. Inactive consoles and other hardware are outside this comparison. Subject to ordinary deck construction rules, a deck may contain multiple copies of one console and different consoles.

## Programs, memory and strength (§3.9.1–4)

The attacker pays a program's install cost and normally installs it faceup and active in the play area. Only programs have a memory cost. This is the number of memory units the installed program requires. It releases them when it becomes uninstalled. An effect raising, reducing or waiving the cost to install a program leaves its memory requirement intact.

If installing a new program would exceed available memory, trash enough existing installed programs during installation for the resulting set, including the new program, to fit. If the limit instead falls or demand rises for another reason, correct the excess at the next checkpoint. Use §10.3.1e to select the programs. F-012 records the unresolved case where no selection can meet the limit. [Install procedure and feasibility](INSTALLATION.md) · [Checkpoint correction](CHECKPOINTS.md)

An icebreaker program has printed numerical strength, which can be zero. Other programs have a dash (–) in the strength position, meaning they have no strength value.

## Using an icebreaker (§3.9.5a–h)

Identify the ability actually present, including abilities gained from another card. An interface ability has the **interface** flag. During the paid ability window of an encounter (§6.9.3b), the attacker may use it on the encountered ice or its subroutines, as its targeting text permits. An interface ability on an icebreaker requires strength at least equal to the encountered ice. If the ability specifies an ice subtype, the ice must have it. Otherwise ice subtype imposes no restriction. A paid strength increase and an interface use are separate abilities.

| When the icebreaker uses its own paid ability to modify its strength | When the modification ends |
|---|---|
| During an encounter, with no other duration | At the end of that encounter. |
| With an additional stated duration | Once both the implicit encounter duration and the applicable stated duration have expired. A run-long pump survives leaving one encounter during the run. Used in an encounter outside a run, it lasts through that encounter. |
| Outside an encounter, with no other applicable duration | At the next checkpoint. |

Sections 3.9.5a,e describe icebreakers as having interface abilities. Baba Yaga has the subtype and strength zero, but its printed text provides hosting and ability gain. Without an actual gained interface ability it offers no interface action. F-016 records this catalog exception. [Baba Yaga comparison](../coverage/CARD-TYPES.md#printed-and-gained-interface-abilities) · [Encounter windows](RUNS.md)

## Resources (§3.10.1–4)

The attacker pays a resource's install cost and normally installs it faceup and active in the play area. Resources have no general installed-count limit. While the attacker is tagged, the defender can use a basic action during their action phase to pay one click and two credits to trash one installed resource. [Publisher rules, chapter 3, pp. 25–30](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=25)
