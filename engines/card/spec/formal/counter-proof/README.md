# Counting counters, paying with them and refilling a card

The [proof](CounterProof.tla) compares three different questions. A considered credit appears in the count for its kind, location and host. It cannot be a physical credit selected for payment. Creating a considered counter also cannot satisfy a trigger that requires physically placing one. For a physical counter on a card, placement is recognized both when it arrives from the bank and when its existing object changes host.

Under the allocator premise that all live object IDs precede the next fresh integer, minting any nonnegative amount adds exactly that many new IDs and preserves every existing row. The recovered mint operation has no parameter for the remaining supply of physical markers. The game must maintain the allocator premise and authorize the mint.

The refill calculation accepts exactly the larger of the current count and the effective recurring value for an active, eligible source. Repeating a refill with those inputs unchanged adds nothing. Initial placement on activation is a distinct operation. The arithmetic assumes that the timing procedure supplied the right controller, activity and current count. [Opening phase](../opening/README.md) · [Restricted spending](../payments/README.md)
