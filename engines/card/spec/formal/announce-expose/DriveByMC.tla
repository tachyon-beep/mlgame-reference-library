------------------------------- MODULE DriveByMC -------------------------------
EXTENDS Section1

VARIABLE frame
vars == <<s, frame>>
Corp == "Corp"
Runner == "Runner"
DriveBy == 3
Zaibatsu == 4
Credit == 5
RootCards == {1, 2}
Fresh == 6
Ability == "DriveByExpose"
AssetCard == "PAD Campaign"
UpgradeCard == "Ash 2X3ZB9CY"
Prints == {AssetCard, UpgradeCard, "Drive By", "Zaibatsu Loyalty"}
Data ==
    [name \in Prints |->
      LET side == IF name = "Drive By" THEN Runner ELSE Corp
      IN [name |-> name, owner |-> side, side |-> side, recurring |-> 0]]
NoCommands(state) == {}
NoOverride(before, command, after) == FALSE
NoCheckpointOverride(state, command) == FALSE

RootSlot(server, slot) == [server |-> server, area |-> "Root", position |-> slot]
CardRow(card, kind, loc, face, installed, rezzed, player) ==
    [card |-> card, form |-> "Card", kind |-> kind, zone |-> "Play",
     loc |-> loc, face |-> face, installed |-> installed, rezzed |-> rezzed,
     front |-> TRUE, host |-> NoHost, placedBy |-> player, virtual |-> FALSE,
     agendaPoints |-> 0, marks |-> {}]
RootRow(id, assetSlot) ==
    IF id = assetSlot THEN CardRow(AssetCard, "Asset", RootSlot(1, id), "Down", TRUE, FALSE, Corp)
    ELSE CardRow(UpgradeCard, "Upgrade", RootSlot(1, id), "Down", TRUE, FALSE, Corp)
DriveByRow == CardRow("Drive By", "Event", "Resolving", "Up", FALSE, FALSE, Runner)
ZaibatsuRow ==
    CardRow("Zaibatsu Loyalty", "Asset", RootSlot(2, 1), "Up", TRUE, TRUE, Corp)
InitialCore(assetSlot) ==
    [obj |-> [id \in 1..Credit |->
        CASE id \in RootCards -> RootRow(id, assetSlot)
          [] id = DriveBy -> DriveByRow
          [] id = Zaibatsu -> ZaibatsuRow
          [] OTHER -> Token("Credit", Pool(Corp), NoHost, Corp, FALSE)],
     next |-> Fresh, past |-> [id \in {} |-> id], reveals |-> {}, pendingTrash |-> {},
     event |-> "BeginInstruction", checkpointDue |-> FALSE, started |-> TRUE,
     turn |-> Runner, outcome |-> "Playing",
     instruction |-> [phase |-> "Choosing", announcements |-> <<>>,
                      ability |-> Ability, ifAble |-> FALSE]]
DummyInitial == InitialCore(1)
Start ==
    \E slot \in RootCards :
        /\ s = InitialCore(slot)
        /\ frame = [stage |-> "Choosing", assetSlot |-> slot, target |-> 0,
                    prevented |-> FALSE]

RootTargets(t) ==
    {id \in CardsIn(t, "Play") : t.obj[id].installed /\
        t.obj[id].loc \in {RootSlot(1, i) : i \in RootCards}}
Announce ==
    /\ frame.stage = "Choosing"
    /\ \E id \in RootTargets(s) :
        /\ DoAnnounce([announcements |-> <<{id}>>, available |-> <<RootTargets(s)>>,
                       wanted |-> <<1>>, ability |-> Ability, ifAble |-> FALSE])
        /\ frame' = [frame EXCEPT !.stage = "Imminent", !.target = id]

PayPrevention ==
    /\ frame.stage = "Imminent" /\ Active(s, Zaibatsu)
    /\ DoSpendCredits([player |-> Corp, selected |-> {Credit}, amount |-> 1,
                      permittedHosted |-> {}, announced |-> TRUE,
                      restrictionsHold |-> TRUE, mandatoryPrevents |-> FALSE,
                      permissionSources |-> [i \in {} |-> i]])
    /\ frame' = [frame EXCEPT !.stage = "Prevented", !.prevented = TRUE]
Expose ==
    /\ frame.stage = "Imminent"
    /\ DoReveal([object |-> frame.target, mode |-> "Expose",
                  viewers |-> Players, ability |-> Ability])
    /\ frame' = [frame EXCEPT !.stage = "Exposed"]
Countered ==
    /\ frame.stage = "Prevented"
    /\ DoCheckpoint([readyForSection1Checks |-> TRUE, simultaneous |-> {}])
    /\ frame' = [frame EXCEPT !.stage = "ExposeFailed"]
Resolve ==
    /\ frame.stage \in {"Exposed", "ExposeFailed"}
    /\ LET id == frame.target
           trash == /\ frame.stage = "Exposed"
                    /\ s.obj[id].kind \in {"Asset", "Upgrade"}
           candidate == IF trash THEN TrashOne(s, id) ELSE s
       IN /\ DoResolve([requested |-> {id}, feasible |-> IF trash THEN {id} ELSE {},
                        revalidated |-> TRUE, applied |-> IF trash THEN {id} ELSE {},
                        effectContract |-> TRUE, candidate |-> candidate])
          /\ frame' = [frame EXCEPT !.stage = "Resolved"]
Finish ==
    /\ frame.stage = "Resolved"
    /\ DoCheckpoint([readyForSection1Checks |-> TRUE, simultaneous |-> {}])
    /\ frame' = [frame EXCEPT !.stage = "Done"]
Step ==
    \/ Announce \/ PayPrevention \/ Expose \/ Countered \/ Resolve \/ Finish
    \/ (frame.stage = "Done" /\ UNCHANGED vars)
DriveBySpec == Start /\ [][Step]_vars /\ WF_vars(Step)
Complete == <>(frame.stage = "Done")

Position(t, id) ==
    [object |-> id, zone |-> t.obj[id].zone, loc |-> t.obj[id].loc, face |-> t.obj[id].face]
Announcement(t) ==
    IF t.instruction.phase = "Choosing" THEN {}
    ELSE {Position(t, id) : id \in t.instruction.announcements[1]}
View(t, player) ==
    [positions |-> {Position(t, id) : id \in RootTargets(t)},
     targets |-> Announcement(t),
     identities |-> {[object |-> id, card |-> t.obj[id].card, kind |-> t.obj[id].kind] :
                    id \in {j \in RootTargets(t) : MayLook(t, player, j)}}]
Swapped(t) ==
    [t EXCEPT !.obj[1].card = t.obj[2].card, !.obj[1].kind = t.obj[2].kind,
              !.obj[2].card = t.obj[1].card, !.obj[2].kind = t.obj[1].kind]
AnnouncementFrame ==
    frame.stage \in {"Choosing", "Imminent"} =>
        LET before == InitialCore(frame.assetSlot)
            expected == IF frame.stage = "Imminent" THEN {Position(before, frame.target)} ELSE {}
        IN /\ s.obj = before.obj /\ s.reveals = before.reveals
           /\ s.next = before.next /\ s.past = before.past
           /\ Announcement(s) = expected
           /\ (frame.stage = "Imminent" =>
                /\ s.event = "AnnounceTargets" /\ s.instruction.phase = "Imminent"
                /\ s.instruction.announcements = <<{frame.target}>>)
Audience ==
    frame.stage \in {"Choosing", "Imminent", "Prevented", "ExposeFailed"} =>
        /\ View(s, Runner).identities = {}
        /\ View(s, Runner) = View(Swapped(s), Runner)
        /\ View(s, Corp).identities =
            {[object |-> id, card |-> s.obj[id].card, kind |-> s.obj[id].kind] : id \in RootCards}
        /\ View(s, Corp) # View(Swapped(s), Corp)
Outcome ==
    /\ (frame.stage # "Choosing" =>
        /\ frame.target \in RootCards
        /\ s.instruction.announcements = <<{frame.target}>>
        /\ \A id \in RootCards \ {frame.target} : s.obj[id] = RootRow(id, frame.assetSlot))
    /\ s.obj[Zaibatsu] = ZaibatsuRow
    /\ Credits(s, Corp) = IF frame.prevented THEN 0 ELSE 1
    /\ (frame.stage \in {"Prevented", "ExposeFailed"} =>
        /\ s.obj[frame.target] = RootRow(frame.target, frame.assetSlot)
        /\ s.reveals = {})
    /\ (frame.stage = "Exposed" =>
        LET id == frame.target
        IN /\ s.obj[id] = RootRow(id, frame.assetSlot)
           /\ s.reveals = {[object |-> id, loc |-> s.obj[id].loc,
                             viewers |-> Players, ability |-> Ability]}
           /\ \A player \in Players : MayLook(s, player, id)
           /\ ~MayLook(s, Runner, 3 - id))
    /\ (frame.stage \in {"Resolved", "Done"} =>
        /\ s.reveals = {}
        /\ IF frame.prevented
            THEN /\ (IF Live(s, frame.target) THEN
                               s.obj[frame.target] = RootRow(frame.target, frame.assetSlot)
                           ELSE FALSE)
                 /\ ~Live(s, Fresh)
            ELSE /\ ~Live(s, frame.target) /\ frame.target \in DOMAIN s.past
                 /\ Live(s, Fresh) /\ s.obj[Fresh].zone = Discard(Corp)
                 /\ s.obj[Fresh].card = RootRow(frame.target, frame.assetSlot).card
                 /\ ~s.obj[Fresh].installed)
================================================================================
