"""Card-specific rulings on the teaching pages of the 1200Z edition.

Each pair is a tagged text run after the earlier reading and terminology edits.
The original baselines and text frames serve the book and the one-page aid.
"""

EDITS = {
    10: (
        (
            "Resolve payment Pet Peeves. If still Overruled, end the attempt. Costs stay paid.",
            "Resolve payment Pet Peeves. If the heart stays active, uncancelled Overruled! ends the Try.",
        ),
    ),
    15: (
        (
            "Overruled ends at step 5 after payment events. Both skip the moment of speaking up from",
            "At step 5 resolve payment Pet Peeves. Uncancelled Overruled! ends the Try only if this Door’s",
        ),
        (
            "contributions and the check. Neither allows a concession. See Overruled! on p. 33.",
            "heart stays active. Both endings skip Speaking Up from contributions, the check and Let It Pass.",
        ),
    ),
    23: (
        (
            "may name Lessons if the route requires it and a visiting Alice who isn’t leading could give it.",
            "may name Lessons if the route needs it and a visiting Alice who isn’t leading can legally give it.",
        ),
        (
            "closing the attempt. For Overruled, first choose and pay for contributions, then resolve any",
            "closing the attempt. For uncancelled Overruled!, choose and pay for contributions, then resolve",
        ),
        (
            "payment Pet Peeves. If Overruled still applies, close the attempt. Both endings skip Speaking Up",
            "payment Pet Peeves. If the Door’s heart stays active, end the Try. Both endings skip Speaking Up",
        ),
        (
            "from contributions and the check, so neither allows a concession. Keep earlier payments, voicings",
            "from contributions, the check and Let It Pass. If the heart became dormant, continue the Try.",
        ),
        (
            "and moments of speaking up. Whenever an attempt ends, discard voiced Notions, then remove",
            "Earlier payments, voicings and Speaking Up events stand. When an attempt ends, discard voiced",
        ),
        (
            "any consumed Once Only pieces still in play. If the attempt reaches Speaking Up, resolve its Pet",
            "Notions, then remove consumed Once Only pieces still in play. At Speaking Up, resolve its Pet",
        ),
    ),
    65: (
        (
            "hold one eligible unused item. One unflustered contributor may take Flustered for +1 to her contribution.",
            "hold one eligible unused item. One unflustered contributor may take Flustered for +1. Fix choices. Mark",
        ),
        (
            "Fix choices. Mark chosen items used. Resolve payment Pet Peeves. If still Overruled, end. Costs stay paid.",
            "chosen items used. Resolve payment Pet Peeves. Uncancelled Overruled! ends the Try if the heart is active.",
        ),
    ),
}
