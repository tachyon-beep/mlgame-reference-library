# Basic actions and card abilities

## Reactions to taking an action (§5.2.2c)

Juli Moreira Lee reacts the first time the Runner takes an action on an installed resource that turn. In the pinned card revision, the reaction removes a hosted power counter and gains one click. The Runner uses Professional Contacts either after a basic credit action or twice in succession. `DirectReactionOrder` observes the first Contacts click payment, its checkpoint, and the Juli reaction before Contacts gains its credit. The final hand and counters distinguish both action sequences. A mutation delays Juli until after Contacts gains its credit and before it draws. The same final balances and completion still pass. The board supplies both installed resources, a nonempty stack, three starting clicks and an empty earlier action history. The checkpoint dispatches the modeled printed reaction. General trigger discovery and pending-instance dispatch are outside the fixture. [Juli Moreira Lee, pinned blob 029240d](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/juli_moreira_lee.json) · [Professional Contacts, pinned blob 4349b64](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/professional_contacts.json) · [Direct timing model](JuliActionMC.tla)

A separate click-spend example exercises the cost checkpoint before nested play. Blue Level Clearance spends one click for basic Play and a second click for its own play cost. Basic Play spends a third click on the next action, which plays Hedge Fund. Jeeves Model Bioroids gives the Corp a click at that action's trigger-cost checkpoint. `TakingReactionBeforeEffect` checks that the Corp has zero clicks after paying and before Jeeves resolves. When Hedge Fund first enters the play procedure, the Corp already has the awarded click, the trigger-cost checkpoint has completed, and Hedge Fund's own play cost is still unpaid. The late reaction mutation moves only the second Jeeves check, to just after Hedge Fund enters play. The timing invariant catches it. The same mutation still passes the original payment attribution, final balances and termination checks. [Blue Level Clearance fixture and pinned inputs](../action-payment/README.md) · [Timing invariant](ActionTakingOrderMC.tla)

## Effects belonging to a basic action (§5.2.3a)

The recovered `TagAdditionalCostChecks105` exercises a single real resource-trash effect. Sebastião imposes a cost for the Connection, and Manuel imposes a second cost while its Threat 3 ability applies. The check pays both costs using distinct physical cards from HQ before trashing the resource. It also rejects omission of one applicable cost and rejects assigning the same card to both. [Recovered inputs and rules source](../action-payment/receipt.json)

`BasicEffectOccurrenceMC` supplies a synthetic sequence with two resource-trash effects on distinct Connections within one basic action. Each effect incurs its own one-card cost, using Sebastião's cost for this bounded projection. With only one card in HQ, the first effect resolves and the second is blocked. With two cards, both resolve and each payment records its effect ID and distinct card. The same effects within a card action carry no basic-action surcharge. An unrelated subtype, effect kind and caller exercise the matching boundary. The first-only mutation bypasses the second charge and fails `PerEffectCharge`. The caller supplies the effect sequence and subtype, and the model abstracts the individual payment and resolution as one transition. The repeated sequence has no printed source in this fixture. [Occurrence model](BasicEffectOccurrenceMC.tla)

## Runner action menu (§5.2.7a)

The bounded Runner action decision draws its basic options from the recovered catalog, applies click and credit balances, and checks the grip for install and play targets. It adds the one-click Professional Contacts action when its installed source is active. TLC explores selecting and paying for each eligible action, including when all six basic actions and the card action are available together. It also checks inactive source, empty grip, insufficient credits for removing a tag, zero clicks, the Corp's action phase and the Runner's discard phase. The board supplies a nonempty stack, an existing central, and zero tags under the recovered interpretation that permits paying to remove a tag even at zero. The equipped fixture uses an affordable event and hardware without additional restrictions. The model stops at trigger-cost payment. Later effects, action-window scheduling, and general card-ability discovery are supplied by the enclosing engine. [Runner menu model](RunnerMenuMC.tla) · [Comprehensive Rules v26.03, §§5.2.1 and 5.2.7](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Verification

Run `bash check.sh RECOVERED_SPEC_DIR TLA2TOOLS_JAR OUTPUT_DIR` from this directory. The script applies the TLC 1.8.0 parser grouping in a scratch directory and retains individual logs under the chosen output directory. The [action-payment receipt](../action-payment/receipt.json) pins TLC, the relevant shared modules and BlueLevelActionMC. Recovered `Section10MC.tla` has SHA-256 `9386b38cc59e1866e7f83aa22ecb1e54b23e16ac4fab06456ad17c626088bc80`. Recovered `Section10Cards.tla` has SHA-256 `1beadaaa6c84a304c097bc471c832de3c0c7a5126b1928c296c076ba10c4cc55`.

| Check | Exit | Generated / distinct / queued | Depth or failure |
| --- | ---: | --- | --- |
| Juli reacts to taking the resource action | 0 | 24 / 22 / 0 | 12 |
| Late Juli reaction | 12 | 6 / 6 / 1 | `DirectReactionOrder` |
| Late Juli reaction with final balances only | 0 | 26 / 22 / 0 | 12 |
| Click-spend reaction before nested play | 0 | 21 / 20 / 0 | 20 |
| Late reaction | 12 | 14 / 14 / 0 | `TakingReactionBeforeEffect` |
| Late reaction with original checks | 0 | 21 / 20 / 0 | 20 |
| Recovered printed resource cost | 0 | 28 / 14 / 0 | 1 |
| Per-effect charge | 0 | 34 / 29 / 0 | 6 |
| Only charge the first effect | 12 | 12 / 12 / 4 | `PerEffectCharge` |
| Runner menu | 0 | 208 / 88 / 0 | 2 |
| Omit basic actions | 12 | Initial state | `BasicAndCardChoices` |
| Omit the card action | 12 | Initial state | `BasicAndCardChoices` |
