"""Editorial overlays for the numbered reference in the Sentence First player manual.

Each old and new string is one complete tagged text run. The approved line
breaks use the existing embedded font, point size and baseline. Runs from
adjacent table cells, card faces and form fields are never reflowed together.
"""

import hashlib
from pathlib import Path

from alice.build import edit_page, require


LEGACY_REFERENCE_SHA256 = "60bd62caeabb22f50d2ef26a912207d9628df02d8fefe22848b631f6d3c67adb"
REFERENCE_SHA256 = "ebcf74240abb8d9dcbe3396076d086e076d9047e38106f9be08196c95c8ff8ed"
READING_EDITS = {
    5: (
        (
            " At “EAT ME” I, send Curious Alice and Nine Feet High. On Minute 1, Curious takes",
            " At row I of “EAT ME”, send Curious Alice and Alice, Nine Feet High. On Minute 1,",
        ),
        (
            "route B and spends 1 Composure for Curiosity 2 against Curiosity 1. On Minute 2, she leads again",
            "Curious Alice leads on B and spends 1 Composure for Curiosity 2 against Curiosity 1. On",
        ),
        (
            "on A, which needs Curiosity 2. This time Wonderland turns a Creature sideways and spends one",
            "Minute 2, she leads on A, which needs Curiosity 2. Wonderland spends one Objection and one",
        ),
        (
            "Comfit and one Objection to demand Curiosity 3. Curious spends 1 Composure and puts her foot",
            "Comfit and turns a Dripping Creature sideways to raise this to Curiosity 3. Curious Alice spends",
        ),
        (
            "down. Her contribution reaches 3. Mark her Flustered and leave her remaining 1 Composure",
            "1 Composure and puts her foot down for Curiosity 3. Mark her Flustered. She has 1 Composure",
        ),
        (
            "where it is. On Minute 3, Nine Feet High leads on A, Tall 2. If Wonderland passes, she pays 1",
            "left. On Minute 3, Alice, Nine Feet High leads on A. If Wonderland passes, she spends",
        ),
        (
            "Composure and clears the last stage. Alice has earned the Cake.",
            "1 Composure for Tall 2, clears the last stage and earns the Cake.",
        ),
    ),
    11: (
        (
            ". Alice brings Ten Inches High, Curious Alice and Nine Feet High,",
            ". Send Curious Alice with Alice, Ten Inches High and",
        ),
        (
            "carrying a set-out Cake. A Card Soldier waits at this Door. Wonderland has enough Comfits to object.",
            "Alice, Nine Feet High. Take the set-out Cake. Wonderland can pay its Card Soldier to object here.",
        ),
        (
            "Ten Inches High leads. Wonderland passes, and Alice passes on a Retort. Pay 1",
            "Alice, Ten Inches High leads. Wonderland passes, and Alice passes on a Retort. The",
        ),
        (
            "Composure for Small 2. Clear the stage.",
            "lead spends 1 Composure to give Small 2 and clear the stage.",
        ),
        (
            "Nine Feet High leads. Wonderland spends one Objection and 1 Comfit, marks the",
            "Alice, Nine Feet High leads. Wonderland spends one Objection and 1 Comfit, marks",
        ),
        (
            "Soldier used and proposes Tall 3. Alice passes on a Retort. Apply the raise. Nine Feet",
            "the Card Soldier used and raises Tall to 3. Alice passes on a Retort. The lead spends",
        ),
        (
            "High spends 1 Composure for Tall 2. Use the pocket for Tall 2 from the Cake.",
            "1 Composure to give Tall 2. The Cake fills the pocket and gives another Tall 2.",
        ),
        (
            "Together they meet Tall 3. Discard the Once Only Cake at close.",
            "Together they meet Tall 3. Discard the Once Only Cake when the Try closes.",
        ),
        (
            "Alice Kept Her Head. At Prize-Giving she scores 2 for Roses and 1 for the invented rule. Remove its",
            "Alice Kept Her Head. At Prize-Giving she scores 2 for Painting the Roses Red (D17) and 1 for its",
        ),
        (
            "Sentence tokens. If no Trial has been chosen and this is the first finish on a printed heart, Wonderland",
            "invented rule. Remove the Door’s Sentence tokens. If this is the first finished Door with a printed",
        ),
        (
            "also books a Trial. Roses’ heart activates only at III for card effects, but the mark already counts for",
            "heart and no Trial has been chosen, Wonderland books a Trial. D17’s heart affects cards only from",
        ),
        (
            "booking at I.",
            "row III. For booking, the printed heart counts even at row I.",
        ),
        (
            "Suppose Alice came without the Cake. Nine Feet High is already Flustered and no second can give",
            "Suppose Alice came without the Cake. Alice, Nine Feet High is already Flustered and no other visitor",
        ),
        (
            "Tall. Alice can stay on this stage. The Soldier has had its turn and its raise expires, so she can spend",
            "can give Tall. Alice may leave this stage open. The Card Soldier has had its turn and its raise expires.",
        ),
        (
            "another Minute to try for Tall 2 again. Or she can Let It Pass. Wonderland immediately scores 1 for",
            "On another Minute, the lead can try again for Tall 2. Or Alice can Let It Pass. Wonderland",
        ),
        (
            "the single missing requirement, Tall.",
            "immediately scores 1 for the single missing requirement, Tall.",
        ),
    ),
    12: (
        (
            "If Alice lets Tall pass, she finishes Roses in a muddle. At Prize-Giving step 3, remove Roses. Alice",
            "If Alice lets Tall pass, she finishes Painting the Roses Red (D17) in a muddle. At Prize-Giving",
        ),
        (
            "scores zero and Wonderland books the Trial if it is still unbooked. Either way, Nine Feet High has",
            "step 3, remove the Door. Alice scores zero. Wonderland books the Trial if it is still unbooked. In",
        ),
        (
            "spent her Composure.",
            "either case, the lead card (Alice, Nine Feet High) has spent its Composure.",
        ),
    ),
    13: (
        (
            "Wonderland starts at 6 and Alice at 7. Alice finishes Roses",
            "Wonderland has 6 points, Alice 7. Alice finishes Painting the",
        ),
        (
            "cleanly with one invented rule and reaches 10 at step 3. Two other Doors are Sentenced, each",
            "Roses Red cleanly. She reaches 10 at step 3 with 2 for the Door and 1 for its invented rule. Two",
        ),
        (
            "with two tokens. A survivor offers its Notice. At step 5, Wonderland collects four points from the",
            "other Doors are Sentenced with two tokens each. A survivor offers its Notice. At step 5",
        ),
        (
            "Sentences and reaches 10. The survivor keeps its unpaid Notice. At step 7 the game ends in a",
            "Wonderland takes four Sentence points and reaches 10. The survivor keeps its unpaid Notice. At",
        ),
        (
            "10-10 draw. If the older Sentence had held three tokens, pay three there and one at the second",
            "step 7 they draw 10-10. If the older Sentenced Door had three tokens, pay three there and one at",
        ),
        (
            "Door. Return the second Door’s last token to the supply. Leave the unpaid Notice on the survivor.",
            "the second Door. Return the second Door’s last token to the supply.",
        ),
    ),
    19: (
        (
            "Wonderland may choose the second Hall Door repeatedly. With three vacancies and Puppy, Pigeon,",
            "Suppose the Hall starts with The Enormous Puppy (D06), The Pigeon’s Nest (D08) and Pig and",
        ),
        (
            "Pig in order, it can take Pigeon, then Pig, then Puppy. If the Hall runs out, leave the remaining spaces",
            "Pepper (D10), in that order. To fill three spaces, Wonderland can pick D08, then D10, then D06. If",
        ),
        (
            "empty. Put each new Door on the right at I. It stays at I this refill. Finish choosing before resolving",
            "the Hall runs out, leave spaces empty. New Doors go on the right and stay at I this refill. Finish",
        ),
        (
            "arrivals. An older Door already at its final row gets no arrival for staying there. If a Door left last",
            "choosing before arrivals. A Door that stays at its final row has no new arrival. If a Door left last",
        ),
        (
            "Chapter, recover once, after all arrivals. Wonderland publicly assigns any off-stage pieces it wishes to",
            "Chapter, recover once after all arrivals. Wonderland publicly assigns any off-stage pieces it chooses",
        ),
        (
            "return to legal spaces, all at once and for free. Then each player secretly chooses a live Door for each",
            "to legal spaces, together and for free. Each player secretly assigns each loose Notion to a live Door",
        ),
        (
            "loose Notion they own, or leaves it loose. Reveal destinations together.",
            "or leaves it loose. Reveal destinations together.",
        ),
    ),
    21: (
        (
            "At Roses, route A of Make Sense of It asks for Lessons 2 and Manners 2 at II, then Lessons 2 and",
            "At Painting the Roses Red (D17), Make Sense of It on route A needs Lessons 2 and Manners 2 at",
        ),
        (
            "Manners 1 at III. Read the row the marker occupies, even when the new number is lower. Crossing",
            "II, then Lessons 2 and Manners 1 at III. Use the current row, even if a number is lower. Crossing",
        ),
        (
            "a printed arrival going forward can bring that piece again. A local panel instruction applies once to",
            "an arrival going forward can bring that piece again. A local panel instruction applies once to",
        ),
    ),
    22: (
        (
            "Mark one of each ordinary Door’s or Trial’s Sentence tokens on entry. At Prize-Giving, capture",
            "When an ordinary Door or Trial enters, mark one of its Sentence tokens. At Prize-Giving step 2,",
        ),
        (
            "which Doors are due. A Door that retreated below its final row before capture is no longer due for",
            "note which Doors are on their final row. A Door that moved back before this step is no longer",
        ),
        (
            "Sentence, even if Alice has already Slipped Away or run Late. Reaching the final row gives Alice",
            "due for Sentence, even if Alice Slipped Away or ran Late. Alice can finish a Door on its final row",
        ),
        (
            "until capture to finish it. A clean or muddled finish at that row removes it without a Sentence.",
            "before this step. A clean or muddled finish removes it without a Sentence.",
        ),
        (
            "before that row. For example, at Roses I, Off With Her Head! can Insist Nerve 1. If Alice then",
            "before activation. At Painting the Roses Red (D17), row I, Off With Her Head! can Insist Nerve 1.",
        ),
        (
            "finishes Roses, cleanly or muddled, Wonderland must book a Trial at Prize-Giving if none has",
            "If Alice finishes cleanly or in a muddle, Wonderland must book a Trial at Prize-Giving if none has",
        ),
    ),
    29: (
        (
            "capability when she locks in the paid contribution choice. Its Pet Peeve fires even if the contribution is",
            "capability when she pays for its contribution. A Personage watching for that capability reacts even if the",
        ),
        (
            "Ignored. The King reacts when Alice commits a carried item to the attempt. The White Rabbit reacts to a",
            "contribution is Ignored. The King reacts when Alice commits a carried item. The White Rabbit reacts to a",
        ),
        (
            "paid Peek before Alice takes the Hint or reveals a piece. The Duchess reacts when Wonderland voices a",
            "paid Peek before Alice gains the Hint or reveals a piece. The Duchess reacts when Wonderland voices a",
        ),
    ),
    62: (
        (
            "height. Nine Feet High can supply Tall at the middle and last stages. Alice Out of Patience can give",
            "height. Alice, Nine Feet High can give Tall at the middle and last stages. Alice Out of Patience can",
        ),
        (
            "Nerve at the first and last. Count the remaining requirements before committing those two alone.",
            "give Nerve at the first and last stages. Check the other requirements before sending those two",
        ),
        (
            "At III the last stage needs both Tall 3 and Nerve 2.",
            "alone. At row III the last stage needs both Tall 3 and Nerve 2.",
        ),
    ),
    63: (
        (
            "Alice at Her Lessons starts on B, then gives Lessons while Ten Inches High gives",
            "Alice at Her Lessons starts on B. In the middle she gives Lessons and",
        ),
        (
            "Curiosity. Ten Inches High finishes small on A. Finish cleanly and start the main game with",
            "Alice, Ten Inches High gives Curiosity. Alice, Ten Inches High finishes on A with Small 2. A",
        ),
        (
            "the Bottle already set out. Carry it on a later visit to give Small 2 once.",
            "clean finish gives Alice the set-out Bottle. Carry it on a later visit to give Small 2 once.",
        ),
        (
            "Curious Alice inspects the cake on B and works out what to do on A. Nine Feet",
            "Curious Alice inspects the cake on B and works out what to do on A.",
        ),
        (
            "High reaches up on A. If a Companion raises Tall, she can put her foot down. Finish cleanly and",
            "Alice, Nine Feet High reaches up on A. If a Companion raises Tall, she can put her foot down.",
        ),
        (
            "start the main game with the Cake already set out. Carry it on a later visit to give Tall 2 once.",
            "A clean finish gives Alice the set-out Cake. Carry it on a later visit to give Tall 2 once.",
        ),
    ),
    65: (
        (
            "Wonderland may pass or spend one Objection on an eligible local piece or matching Notion. Pay a piece’s",
            "Wonderland may pass or spend one Objection on an eligible local piece or matching Notion. Pay the",
        ),
        (
            "cost and mark it used. A Notion sleeved here is prepaid. From hand, pay its price with Toll 1 (one in total per night).",
            "piece’s price and mark it used. A Notion sleeved here is prepaid. Once per night, Wonderland may voice an Objection",
        ),
        (
            "Alice chooses any offered bargain now.",
            "from hand. Pay its price with Toll 1. Alice chooses any offered bargain now.",
        ),
    ),
}


def apply_reading_edits(book, source_path, manual_version):
    """Apply the reviewed reference copy to the in-memory manual assembly."""
    expected = REFERENCE_SHA256 if manual_version == "0001.20261130T1200Z" else LEGACY_REFERENCE_SHA256
    with Path(source_path).open("rb") as src:
        require(
            hashlib.file_digest(src, "sha256").hexdigest() == expected,
            f"Numbered reference does not match the stock required by manual {manual_version}",
        )
    for number, pairs in READING_EDITS.items():
        changes = [{"was": old, "now": new} for old, new in pairs]
        edit_page(book.pages[number - 1], changes, manual_version, None, replace_ligatures=True)
