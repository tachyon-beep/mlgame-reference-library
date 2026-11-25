------------------------ MODULE ZonePresentationMC ------------------------
EXTENDS Section8
CONSTANT Mutation
VARIABLE player
BeforeCard ==
    [kind |-> IF player="Corp" THEN "Operation" ELSE "Event",form |-> "Card",
     side |-> player,host |-> 0,zone |-> IF player="Corp" THEN "CorpHand" ELSE "RunnerHand",
     loc |-> "None",area |-> "None",server |-> "None",serverKind |-> "None",position |-> "None",
     installed |-> FALSE,face |-> "NA",rezzed |-> FALSE,marks |-> {},subtypes |-> {}]
Placed == PlayedPlacementRow8(BeforeCard,TRUE)
PlayedAtZone ==
    LET frame == OpenPlay8(23,1,player,"Action")
        next == [frame EXCEPT !.object=2,!.stage="8.6.7b",!.kind=BeforeCard.kind]
        location == IF Mutation="GivePlayedCardRoot"
                    THEN PlayLocation4([Placed EXCEPT !.area="Root",!.server="HQ"],0)
                    ELSE PlayLocation4(Placed,0)
    IN /\ BeginPlay8(frame,next,[id \in {1} |-> BeforeCard],[id \in {2} |-> Placed],2,{1},TRUE)
       /\ Placed.zone="Play" /\ ~Placed.installed /\ Placed.host=0
       /\ Placed.server="None" /\ Placed.position="None" /\ location=[kind |-> "Zone",zone |-> "Play"]
RemoteOrientation ==
    /\ RemoteTableLayout4.roots = "VerticalRowAwayFromCentrals"
    /\ RemoteTableLayout4.ice = "HorizontalInFrontOutward"
Spec == player \in {"Corp","Runner"} /\ [][UNCHANGED player]_player
=============================================================================
