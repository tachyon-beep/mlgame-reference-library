# Zones, visibility and servers

The defender is the Corp and the attacker is the Runner. Each has a deck, hand, discard pile and score area. They share the play area, bank, set-aside zone and removed-from-game zone. Every card in the game occupies exactly one zone. A zone can contain more specific **locations**. The destination of a move is its intended location. [Publisher rules, chapter 4, pp. 30–36](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=30)

## Where a card is and who may see it (§4.1)

| Zone | Who may inspect the cards under the ordinary rules? | What about order? |
|---|---|---|
| Deck | Neither player. Both may count it. | Preserve depth from the top. |
| Hand | Its holder. Both may count it. | Holder may rearrange freely. |
| Discard pile | Both, except that only the defender may inspect facedown cards in Archives. Both may count either pile. | The player whose zone it is may rearrange freely. |
| Score area | Both may inspect and count agendas. | The player whose zone it is may rearrange freely. |
| Play area | Both may inspect faceup cards. Only the controller may inspect a facedown card. Counts and locations are always public. | Preserve ice positions and disclose root installation order. |
| Bank | Public supply of counters. | Cards never occupy this zone. |
| Set aside | Both may inspect faceup cards. A controller may look at their facedown cards (§1.21.2a). | The controller may rearrange within a facedown group. Preserve separate groups for distinct effects. |
| Removed from game | Both may inspect and count all removed cards. | No positional rule. |

A deck is **hidden** even from its owner. Ordinarily only the controller may inspect a **secret** hand. Cards in hands and decks have neither formal faceup nor facedown status, even though decks lie physically facedown (§1.21.1a). The other zone types are **public**, subject to face status. For a hosted object its location is its host. Some objects have specific positions in play. For an object without a more specific location, its zone gives its location.

**After seeing a card.** A player can remember a card they saw. Permission to look again depends on the current zone and effect. While accessing an ordinary deck card the attacker may inspect it; the defender receives no access-based look. During a breach an accessed object remains visible to the attacker through the rest of that breach (§7.3.1a). In the Poétrï Luxury Brands example, the attacker can tell whether a card subsequently installed from HQ was one they accessed earlier in this breach. This does not grant an ongoing right to inspect the facedown installed card after the breach. An effect revealing a card can instead make it visible to both players for its stated duration. [Card visibility](CORE-PAYMENTS-AND-CHOICES.md) · [Access permissions](BREACH-AND-ACCESS.md)

A rule or effect can move an object. At the instant a card changes zones it leaves one and enters the other. When a move requires a particular attribute, reveal a qualifying facedown card or card in a hidden zone before the move. For installation apply the special verification rules in §8.5.13. Searches specify when to verify the find. In the publisher's example, the defender reveals a facedown operation in Archives before returning it to HQ with Clone Suffrage Movement. A card outside the game occupies no zone and supplies no effects. Only an ability explicitly bringing extra cards into the game can affect it. [Movement and draw](CARD-MOVEMENT-AND-DRAW.md) · [Installation](INSTALLATION.md) · [Searching](PLAY-SEARCH-AND-SWAP.md)

## Draw decks and hands (§§4.2–4.3)

The deck each player presents during setup becomes that player's draw deck. The defender's deck is **R&D** (Research and Development). The attacker's is the **stack**. Keep each deck physically facedown. Preserve its order except as a rule or card ability directs. A player searching a deck may reorder the searched cards and need not disclose where a find was. Shuffle the deck on completing the search, including a failed search. Both decks normally contain inactive cards. A required defender draw that R&D cannot supply awards the attacker the win immediately. Drawing the last available card exactly is legal. [Drawing several cards](CARD-MOVEMENT-AND-DRAW.md)

The defender's hand is **HQ** (Headquarters). The attacker's is the **grip**. Draw a starting hand during setup. Draws and other authorized moves can add cards to a hand. Hand cards are ordinarily inactive. Either player may count either hand at any time. The usual maximum hand size is five. A player can hold more during the turn and must discard excess cards in their own discard phase.

## Discards and score areas (§§4.4–4.5)

Both discard piles start empty and receive trashed or discarded cards. Their contents are ordinarily inactive. The attacker's **heap** is open for both players to inspect at any time. When a defender card is trashed or discarded, use its visibility **to the attacker at that moment**. Put a visible card faceup in **Archives** and an unseen card facedown. Turn facedown cards sideways so the attacker can see they are present. The defender may inspect them at any time. A discard from HQ in the discard step goes facedown even if the attacker accessed it previously (§5.5.2a). When a breach flips the existing Archives cards faceup, they remain public. A later facedown arrival stays facedown. On accessing it, the attacker gains the breach-specific look at that object; after the breach, ordinary inspection rights resume. [Breach and access](BREACH-AND-ACCESS.md)

The player whose hand, discard pile or score area it is may rearrange its contents at any time. Public inspection or counting by the opponent does not give that opponent the choice of arrangement. For example, the attacker can arrange stolen agendas in their own score area even though the defender originally supplied the cards. Rearranging Archives preserves each card’s face status.

Both score areas start empty. Place scored or stolen agendas in the appropriate player's score area. Agendas there are open information to both players. They are active in the defender's score area and inactive in the attacker's unless card text provides otherwise. [Agenda characteristics](CARD-TYPES.md)

## Objects in play (§4.6.1–5)

The shared play area normally begins with the two active identities. A setup ability can start other cards there. Defender agendas, assets, ice and upgrades normally enter play inactive. Rezzed assets, ice and upgrades are active. Agendas follow §3.2.3, including its special rule for an agenda whose printed text directs faceup installation. Attacker hardware, programs and resources normally install faceup and active. An attacker card installed or turned facedown is inactive. Attacker cards do not use the defender's rez status. An event or operation enters play faceup **and inactive** at §8.6.7a. It becomes active at §8.6.7c after payment and its checkpoint. Its ordinary destination after resolution is discard. A visible card can therefore still be inactive. [Card types](CARD-TYPES.md) · [Playing a card](PLAY-SEARCH-AND-SWAP.md)

The attacker's identity and unhosted rig cards, and events and operations being played, have no particular position within play. A card can provide an installation location for another card. Host and hosted card are then in play, and the host relationship may affect the install or either card. An effect can also host a card in play **without installing it**. That hosted card remains uninstalled and inactive.

Credits in play belong in a player's credit pool, the bad publicity fund, or on a host. Unhosted tags and bad publicity counters have no particular position in play. Other counters appear on hosts or serve as nonfunctional play aids.

## Server contents, roots and protecting ice (§4.6.6–7)

A server is a set of installation locations and a possible run destination. Whenever the defender installs an agenda, asset, ice or upgrade, choose its server. Moving it from that server requires explicit authority. Every server has a root and can have protecting ice. In a root place all cards together with the same orientation. Installation order is public. Arrangement must conceal the type of a facedown remote-root card.

| Server | Cards in the server | Cards installed in the root | Physical marker |
|---|---|---|---|
| HQ | Defender's hand | Upgrades | Defender identity. It is in play and occupies neither HQ, its root nor a protecting position. |
| R&D | Defender's deck | Upgrades | Deck. Its cards stay in the deck zone. |
| Archives | Defender's discard pile | Upgrades | Discard pile. Its cards stay in the discard zone. |
| Remote | Root cards | Up to one agenda or asset in total, plus upgrades | Place separate remote roots in a row away from the centrals. |

All three centrals exist throughout the game. Keep central upgrades vertical near their marker, behind the identity at HQ, and ice horizontal in front extending toward the attacker. Use the same vertical root and horizontal ice layout for each remote. Any number of upgrades can share a root subject to restrictions. Check server-specific install conditions and the one-region limit, including the region asset Lady Liberty. [Installation](INSTALLATION.md) · [Region occupancy](CARD-TYPES.md)

**Resolving “this server” and “another server” (§4.6.6i–k).** Use the server associated with the source's location, including the corresponding central for a card in its zone. A hosted object's reference uses its host's server. If the ability's trigger or cost moves the source out of the server, root or protecting position to a different server or a location without a server, use its previous server throughout the ability. Likewise keep its previous server if the ability moves its own source during resolution. In the publisher's Border Control examples, trashing it as a cost preserves its former server for the subroutine, but it no longer counts as protecting ice. Turning it faceup in Archives without moving it gives Archives as the reference.

For a card now or previously associated with a server, “another server” excludes the server identified by that reference. For a linked ability referring to a server choice, exclude the chosen server. When neither applies and a run is underway, exclude the attacked server.

## Creating, maintaining and losing remotes (§4.6.8)

Start with no remote servers. Declare a new remote as the destination for an upcoming install to create it. Ordinarily there is no maximum number. Either a root card or protecting ice alone can sustain the server. An empty remote ceases to exist at the next checkpoint. When it is the destination of an installation, preserve that same server through checkpoints until the install effect completes, even if its last card was trashed (§§8.5.8–9). If this happens to the attacked server, finish any currently open paid ability window before ending the run. Preserve an already declared success or failure. Otherwise the run is neither successful nor unsuccessful. [Installation timing](INSTALLATION.md) · [Ending a run](RUNS.md)

An active remote limit prevents creating a server that would exceed it. If remotes already exceed an active limit at checkpoint step §10.3.1e, the defender chooses exactly the allowed number to keep. Trash all cards in each unchosen root and all ice protecting it. [Checkpoint procedure](CHECKPOINTS.md)

## Protecting positions (§4.6.9)

Identify a piece of ice by its server and the number of other ice between it and the server. The innermost has none between it and the server. The outermost has none farther out. A lone piece is both. For ice on different servers this chapter compares the number of pieces of ice inward. The run procedure compares the number of positions inward. With an empty position that still exists, record both counts. For example, the sole remaining ice above an occupied vacancy has zero ice and one position inward. [Definition question F-023](../coverage/UPSTREAM-FEEDBACK.md#f-023--comparing-two-ice-while-an-inward-position-is-vacant) Install new ice outermost unless directed otherwise. When that count changes for ice being approached, encountered or passed, its position and the attacker's position shift together. [Run positioning](RUNS.md)

## Bank, set aside and removal (§§4.7–4.9)

**Bank (§4.7).** The shared inactive bank has an unlimited supply of counters. Unless instructed otherwise, take counters from it when gaining them or placing or loading them on cards. Return credits and other counters spent as costs to the bank. At checkpoints, return counters in illegal locations to the bank.

**Set aside (§4.8).** Move an object to this shared inactive holding zone when directed. An ability can see this zone only if it sets objects aside or expressly refers to set-aside objects. To other abilities, a card leaving set aside enters its destination directly from its location before being set aside. In the publisher's Exile example, a program found in the heap by Test Run still counts as installed from the heap.

Cards set aside by a card ability normally go faceup unless directed otherwise. A search sets found cards aside facedown while the search finishes, including any deck shuffle. Some paid abilities whose cost uninstalls or forfeits their source set all its hosted cards and counters aside **as the cost is paid** when its effects refer to or act on those hosted objects (§9.5.5). Group facedown cards by the effect setting them aside. The group's controller may freely reorder them. In the publisher's Daily Business Show example, the defender may mix two cards drawn together before putting one on the bottom of R&D, without revealing whether it was the card the attacker had previously accessed. [Searching](PLAY-SEARCH-AND-SWAP.md) · [Simultaneous draws](CARD-MOVEMENT-AND-DRAW.md)

**Removed from game (§4.9).** Removing a card moves it to the shared removed-from-game zone, outside both players' control until game end. Forfeiting an agenda removes it. Removed cards are inactive. Both players may inspect and count them at any time. They cannot leave that zone or otherwise be interacted with.
