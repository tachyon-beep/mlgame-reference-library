"""Player-facing choices and payments in the opener, night procedure and table reference."""

TERMS = {
    4: (
        (
            "Spend the point you reserved. The lead may contribute one matching capability. The other visitor",
            "The Alice you named spends her reserved point and may give one matching capability. The other",
        ),
        (
            "may spend 1 of her own Composure to contribute one matching capability. Add their values if",
            "visiting Alice may spend 1 of her own Composure for one matching capability. Add values that",
        ),
        (
            "both match the same requirement. One unflustered contributor may put her foot down to add 1",
            "match the same requirement. One unflustered contributor may put her foot down to add 1",
        ),
        (
            ". If short, you can stay here and spend another Minute to Try again, choosing your",
            ". If short, you may spend another Minute to Try again. Choose an open route and",
        ),
        (
            "route and lead anew. The Creature’s raise lasted only for the previous Try. Or ",
            "name which Alice leads. The Creature’s raise expires when its Try ends. Or ",
        ),
    ),
    9: (
        (
            " to reveal one eligible unknown piece there. At",
            " to reveal one eligible unknown piece there.",
        ),
        (
            "declaration she may spend only the target Door’s Hints. Resolve each reveal and its events before",
            "When declaring a Try or a soft spot, Alice may spend Hints only at the Door she is visiting.",
        ),
        (
            "the next. A Peek costs Composure and can earn a Hint or reveal directly. Spending an existing",
            "Resolve each reveal and its events before the next. A Peek costs Composure and can earn a Hint",
        ),
        (
            "Hint costs neither a Turn nor Composure.",
            "or reveal directly. Spending a Hint costs neither a Turn nor Composure.",
        ),
    ),
    10: (
        (
            " Spend one Minute. Name an open route of the current stage, or the soft spot you",
            " Spend one Minute. Name an open route of the current stage or the soft spot you",
        ),
        (
            "are working. Reserve 1 Composure from a visiting Alice able to lead. Alice may spend local",
            "are working. Name a visiting Alice to lead and reserve 1 of her Composure. A Shushed Alice",
        ),
        (
            "Hints.",
            "cannot lead or spend Composure. You may spend Hints only at the Door you are visiting.",
        ),
        (
            "ends the attempt, release the lead’s reserved Composure and go to ”Whenever an attempt",
            "ends the attempt, release the Composure reserved by the Alice you named. Go to",
        ),
        (
            "ends” below. The Minute and all earlier costs stay spent.",
            "“Whenever an attempt ends” below. The Minute and all earlier costs stay spent.",
        ),
        (
            "Choose all contributions and pay together. The lead spends her reserved",
            "Choose contributions and pay together. The Alice you named spends",
        ),
        (
            "point and may give one matching capability or none. A second visitor may spend 1 Composure",
            "her reserved point. She may give one matching capability. One other visiting Alice may spend",
        ),
        (
            "to give one positive match. Alice may use one eligible unused carried item in a free pocket.",
            "1 of her own Composure to give one matching capability above zero. Each source adds to",
        ),
        (
            "A capability or “counts as met” Retort reserves the pocket. Cancellation leaves it free.",
            "one requirement. Both Alices may add to the same one. Surplus stays there. A free pocket",
        ),
        (
            "Each source adds one capability to one requirement. Values add there. Surplus cannot transfer.",
            "may hold one eligible unused carried item. A capability or “counts as met” Retort reserves",
        ),
        (
            "One contributing, unflustered Alice may put her foot down for +1 to her contribution and",
            "it. Cancellation leaves it free. One unflustered contributor may put her foot down for +1 to",
        ),
        (
            "become Flustered. Fix the choices. Mark any committed item used for the night, then resolve",
            "her contribution. Mark her Flustered. Fix choices. Mark committed items used for the night.",
        ),
        (
            "payment Pet Peeves. If Overruled still applies, end the attempt. All costs stay paid.",
            "Resolve payment Pet Peeves. If still Overruled, end the attempt. Costs stay paid.",
        ),
    ),
    11: (
        ("Source", "Piece or card"),
        (
            "Check that the source can make the proposed change.",
            "Check that the piece or card can make this change.",
        ),
        (
            "Alice, Ten Inches High leads. Wonderland passes, and Alice passes on a Retort. The",
            "Alice, Ten Inches High leads. Wonderland passes. Alice passes on a Retort.",
        ),
        (
            "lead spends 1 Composure to give Small 2 and clear the stage.",
            "Alice, Ten Inches High spends 1 Composure for Small 2 and clears the stage.",
        ),
        (
            "Curious Alice leads. Both players pass in their windows. Pay 1 Composure for Curiosity",
            "Curious Alice leads. Both players pass. Curious Alice spends 1 Composure for",
        ),
        (
            "2. Clear the stage.",
            "Curiosity 2 and clears the stage.",
        ),
        (
            "the Card Soldier used and raises Tall to 3. Alice passes on a Retort. The lead spends",
            "the Card Soldier used and proposes Tall 3. Alice passes on a Retort. Apply the raise.",
        ),
        (
            "1 Composure to give Tall 2. The Cake fills the pocket and gives another Tall 2.",
            "Alice, Nine Feet High spends 1 Composure for Tall 2. The Cake adds Tall 2 in the",
        ),
        (
            "Together they meet Tall 3. Discard the Once Only Cake when the Try closes.",
            "pocket. Tall 4 meets Tall 3. Discard the Once Only Cake when the Try ends.",
        ),
        (
            "can give Tall. Alice may leave this stage open. The Card Soldier has had its turn and its raise expires.",
            "can give Tall. Alice may leave this stage open. The Card Soldier stays used and its raise expires. On",
        ),
        (
            "On another Minute, the lead can try again for Tall 2. Or Alice can Let It Pass. Wonderland",
            "another Minute, Alice, Nine Feet High can try again for Tall 2. Or Alice can Let It Pass. Wonderland",
        ),
        (
            "Wonderland may pass. To object, choose an eligible source below, spend one Objection and pay its price.",
            "Wonderland may pass. To object, pick an eligible piece or card, spend one Objection and pay its price.",
        ),
    ),
    65: (
        (
            "Each Minute, Try the current stage, work a soft spot, Peek or Slip Away. A Try or soft spot uses these seven",
            "Each Minute, Try the current stage, work a soft spot, Peek or Slip Away. Follow steps 1–7 for a Try or soft",
        ),
        (
            "steps. Resolve a Pet Peeve as soon as its event happens.",
            "spot. Resolve Pet Peeves as they happen. Two Alices may add to the same requirement at step 5.",
        ),
        (
            " Spend the Minute. Name the route or soft spot and reserve 1 Composure from the lead. Alice",
            " Spend one Minute. Name the route or soft spot and a visiting Alice to lead. Reserve 1 of her",
        ),
        (
            "may spend local Hints.",
            "Composure. A Shushed Alice cannot lead. You may spend Hints only at the Door you are visiting.",
        ),
        (
            "Alice may voice one matching Retort even if Wonderland passes. From hand, pay its price.",
            "Alice may voice one matching Retort even after a pass. From hand, pay its price. A capability",
        ),
        (
            "Cancellation stops the effect. The cancelled Objection’s payment, use mark and earlier events stand.",
            "or “counts as met” Retort reserves the pocket. Cancelling stops the effect. Costs, use and events stand.",
        ),
        (
            "Resolve the surviving Objection. If Turned Away ends the attempt, release the lead’s",
            "Resolve the surviving Objection. If Turned Away ends the attempt, release the named",
        ),
        (
            "reserved Composure and go to ”Whenever an attempt ends”. Earlier costs stay paid.",
            "Alice’s reserved point. Follow “Whenever an attempt ends”. The Minute and earlier costs stay spent.",
        ),
        (
            "Pay the lead’s reserved point. A matching second may spend 1 Composure.",
            "Spend the named Alice’s reserved point. She may give one match. One other",
        ),
        (
            "A capability or “counts as met” Retort reserves the pocket. If free, it may hold one eligible unused item.",
            "visiting Alice may spend 1 of her own Composure for one positive matching capability. A free pocket may",
        ),
        (
            "One unflustered contributor may take Flustered for +1. Lock choices and mark any committed item used.",
            "hold one eligible unused item. One unflustered contributor may take Flustered for +1 to her contribution.",
        ),
        (
            "Resolve payment Pet Peeves. If still Overruled, keep costs paid and go to “Whenever an attempt ends”.",
            "Fix choices. Mark chosen items used. Resolve payment Pet Peeves. If still Overruled, end. Costs stay paid.",
        ),
    ),
}


# The issued inline caption starts underneath the final letters of its heading.
# Shift it into the free space between that heading and the right margin.
CAPTION_X = {
    (
        11,
        "Wonderland may pass. To object, choose an eligible source below, spend one Objection and pay its price.",
    ): 174
}
