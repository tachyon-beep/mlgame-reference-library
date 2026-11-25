# Counters, credits, clicks and control

When a card leaves play, establish which object the effect follows and who controls it. For a payment, distinguish counters a player holds from counters hosted on a card.

[Preparation and card activity](CORE.md) · [Objects and control](CORE-OBJECTS.md) · [Targets and costs](CORE-PAYMENTS-AND-CHOICES.md) · [Publisher chapter 1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=4)

## Use counters and tokens (§1.9)

[Counter conversions](ADDITIONAL-RULES.md)

**1.9.1 (a)** Use markers or an equivalent record to track resources, effects and statuses on players and cards. Read “token” and “counter” as names for the same thing.

**1.9.2 (a–b)** Both players draw counters from an unlimited common bank when instructed. Neither controls or can spend the bank’s counters. Substitute markers if the physical supply runs out. When an instruction places a counter on a card and omits its origin, supply it from the bank. Moving an existing counter onto a card satisfies a placement check just as taking one from the bank does.

**1.9.3** After an ability converts a card to a counter, use that physical card to represent the counter in play. Apply §10.1.4 when it changes zones.

**1.9.4** Count a counter granted solely by a “has” or “considered to have” effect for its usual information and effects. That effect produces no placement or gain event. The considered counter cannot be moved, removed or spent.

**1.9.5 (a–j)** Identify a counter as credit, click, tag, bad publicity, core damage, advancement, virus, power, agenda or condition before applying type-specific rules. Credit markers represent currency in either player’s pool and can also be placed on cards. A player may track either clicks spent or clicks remaining with click markers during their turn. Record tags on the attacker with tag counters. Record the defender’s bad publicity with bad publicity counters. Give the attacker one core damage marker for each point of core damage suffered. Use advancement counters on installed agendas to track progress toward scoring. Other cards can use them too. A defender purge can remove virus counters. Their use extends beyond virus programs. Apply the relevant card text to power counters. The counter type supplies no additional rule. Agenda counters commonly occur on scored agendas. Their type has no special rules of its own. Consult the relevant card text for what they do. Apply a condition counter’s own rules text while the counter is hosted on a card.

## Gain, lose or spend credits (§1.10)

[Turn timing](TIMING-REFERENCE.md)

**1.10.1** Count credits by marked value when paying a cost. One marker usually represents one credit, and a clearly marked marker can represent more.

**1.10.2** Each player keeps a separate pool of spendable credits. Either player may know each pool’s total.

**1.10.3 (a–c)** Update the player’s pool for credits entering or leaving it through gains, losses or payments. Count any credit entering a player’s pool as gained, including a credit taken from a card. For compulsory credit loss, return credits from the pool to the bank, stopping when the pool is empty. Leave hosted credits alone. For a payment, return the required value to the bank. The payer chooses the split between their pool and any card sources authorized for that payment. “Pay” and “spend” mean the same thing.

**1.10.4 (a–d)** Keep hosted credits separate from the player’s pool. An ability must authorize interaction with those credits. Taking credits from a card moves them into the player’s pool and counts as gaining them. Permission to spend hosted credits on a specified action or ability makes them available when paying for that purpose. A time-limited general permission makes the card’s credits available for any spending during that period. A forced loss still comes from the pool. Spending a hosted credit counts as using the card that authorized the expenditure.

**1.10.5 (a–d)** Apply the activation and replenishment rules below to a recurring-credit symbol. For a recurring value N, add N credits when the card becomes active. On its controller’s turn, top up any shortfall before turn-begin triggers are met. Place the initial credits at active installation step 8.5.16e, event or operation play step 8.6.7c, or immediately on turning faceup or scoring, as applicable. Refill at 5.6.1c for the defender or 5.7.1c for the attacker, ahead of other beginning-of-turn abilities resolving. A refill adds only the shortfall. A card already at or above its recurring value receives nothing.

## Gain, lose or spend clicks (§1.11)

**1.11.1** Each click counter represents one unit a player can spend on actions or abilities.

**1.11.2 (a–b)** At the first step of the player’s turn, grant the turn’s click allotment for the action phase. Grant the defender three clicks on its turn. Grant the attacker four clicks on their turn.

**1.11.3 (a–c)** Track click gains, losses and expenditures as distinct operations on the player’s available clicks. An increase in available clicks counts as gaining clicks. Both a loss and an expenditure reduce clicks. Match an ability’s condition or restriction to the specific event that occurred. Treat a paid ability whose cost starts with a click as an action under §5.2. Other click expenditures during that player’s turn carry no additional timing restriction from this rule.

**1.11.4** Play a priority card only through the basic event or operation play action with zero clicks previously spent this turn. Earlier click loss preserves eligibility.

## Follow an object through movement (§1.12)

[Movement and draw](CARD-MOVEMENT-AND-DRAW.md)

**1.12.1** Track the card or counter as one object during its occurrence in a zone. A change of zone starts a fresh object.

**1.12.2 (a)** Drop object-specific restrictions and effects when identity changes. A reinstalled copy can use its once-per-turn ability again. The ability moving a card can follow its new object to carry out later instructions of that same ability.

**1.12.3** Moving a card to a hidden or secret location breaks object identity even within the same zone, as when a shuffle hides a previously located card.

**1.12.4** Preserve identity and existing references when a card or counter moves to a known location within its zone.

**1.12.5** Turning a card over preserves object identity, including use restrictions already incurred.

**1.12.6 (a)** Retire the old object when identity changes. Consult its historical occurrence when counting past events such as distinct ice passed this run. Attribute an ongoing lingering effect to its original source object after that object disappears. Resolve source-relative references against that origin.

## Host cards and counters (§1.13)

[Hosting procedure](HOSTING.md)

**1.13.1 (a)** Placing or loading an object onto a card makes the card its host and the object its hosted item. A card can serve as a host only in the play area or a score area.

**1.13.2 (a–c)** Track hosted and installed status independently. A hosted card can be installed or uninstalled. Hosting a previously uninstalled card leaves it uninstalled unless the instruction includes installation. Uninstall an installed defender card when it becomes hosted on an attacker card. When installing a hosted card, end its existing host relationship at step 8.5.16a.

**1.13.3** Exclude hosted counters when counting or removing counters a player has. Hosted bad publicity therefore supplies no bad-publicity credits.

**1.13.4** Each hosted object has exactly one immediate host.

**1.13.5** Apply a numerical hosting limit only if an ability imposes one.

**1.13.6 (a–d)** Require a card ability to create or permit each host relationship, under the wording here (see [F-013](../coverage/UPSTREAM-FEEDBACK.md) for rules-supplied counter placement), even when the proposed host occupies an eligible location. If a host describes eligible cards or capacity and has no ability directly hosting them, offer it as an install destination at 8.5.16b for cards within those limits. If that host also has abilities that put cards onto itself, use those abilities to host cards there. An unrelated install cannot select it as a destination. For a mandatory host, verify a qualifying destination before starting the install and select a qualifying destination during installation. An event or operation can become an installed hosted condition counter only through its own conversion ability. Reject an ordinary install effect targeting it.

**1.13.7 (a–d)** Determine a hosted card’s orientation separately from its hosted status. Either orientation is possible. A hosted install uses the card’s usual installation orientation unless the instruction overrides it. Hosting without installation defaults to faceup unless otherwise specified. Keep installed facedown hosted cards individually distinguishable. Disclose the order of their installation or turning facedown. Group uninstalled facedown cards by immediate host. Their controller can rearrange cards freely within each unordered group.

**1.13.8** After installation, require an explicit ability instruction to host the card on a new card before allowing a player to change its hosted status.

**1.13.9** Count only direct hosting. If A hosts B and B hosts C, a benefit for cards hosted on A does not reach C.

**1.13.10** Read a card’s reference to a “hosted” object as referring to its own directly hosted objects.

**1.13.11** Spending or removing a hosted object leaves the host unaffected by that removal.

**1.13.12** Move an object into the host’s zone upon hosting. End the original relationship when the object leaves that zone or gains a different host.

**1.13.13** At the next checkpoint after a host changes zone, trash every descendant at every depth without prevention. Preserve hosting on a transfer between the two score areas.

**1.13.14** A condition counter can itself host under the card-hosting rules. Other counter types cannot host.

## Determine who controls a card, counter or ability (§1.14)

[Zones and visibility](ZONES.md)

**1.14.1 (a–b)** Determine a card’s owner from who supplied it at setup as an identity, deck card or accompanying extra. Keep the card’s original owner after conversion into a counter. Give an ordinary counter no owner.

**1.14.2 (a–g)** Determine the player responsible for an object by applying its location and object-type control rules. For a card in the play area, control belongs to the player who installed or placed it there. The player whose score area holds an agenda controls the agenda object. Outside the specified play-area and score-area cases, a card’s owner controls it. Each player controls the credits in their own pool. Assign control of bad publicity to the defender and tags to the attacker, subject to the hosted-counter rule. For a hosted counter, determine control from the immediate host’s controller. Leave click markers and core damage markers without a controller.

**1.14.3 (a)** Require the payer to control objects used to pay a cost unless a specific exception applies. Allow either player to remove tags or bad publicity from either player to pay a cost that calls for it.

**1.14.4 (a–b)** By default, the source’s controller controls the ability. Only its controller may use it. Default control of an agenda ability to the defender even when the attacker controls the scored card. An ability reserving its use to a named player belongs to that player, regardless of who controls the source.

**1.14.5 (a)** The ability controller performs the effect and chooses for it unless the text assigns a part to someone else. That player performs and chooses for the assigned part. For a trigger requiring a particular player to perform an effect, identify who actually performed the relevant instruction, including any explicitly assigned performer.

**Reading a click marker (§1.9.5b).** Choose whether your markers show expenditure or the balance still available. Starting with three clicks, spending one leaves two and records one spent. Losing one instead also leaves two, but records none spent. When an ability checks how many clicks were spent, use the expenditure history.
