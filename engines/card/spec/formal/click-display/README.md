# Reading the active player's click markers

A player can use physical markers to show either how many clicks they have spent or how many they have left. Consider two players who start with three clicks. One spends a click; the other loses a click to an effect. Both have two left, but only the first spent a click. Gaining an extra click also changes the remaining count without undoing an earlier spend.

This observation contract reads the active seat's click balance and expenditure from the recovered Section 1 state. TLC compares both readings against a separate action history, for either seat and every three-step sequence of single gains, losses and spends available in the fixture. This is an abstract display check for a prepared turn fragment, with no claim about a physical board layout. Subtracting current clicks from the initial allotment fails when a change was a gain or loss. “Token” and “counter” are interchangeable names for a game piece in the rulebook; that vocabulary statement has its own textual mapping. [Model](ClickDisplayMC.tla) · [Receipt](receipt.json)

For a replay, stage the sources and configurations named in the receipt, apply the shared [parser patch](../nested-branches/recovered-section1-sany.patch) to Section1 in the scratch directory, and run the recorded invocation for each configuration.
