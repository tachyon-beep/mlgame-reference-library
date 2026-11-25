# ProgrammeCard
The large programme card (70 × 120mm, tarot size) that sits on the board with its dial, routes and points in view of both seats.

**Consumer provides:** the programme ID and size (Minor/Major), its faction, its name and place, the dial (final position, Hold position, the position where it turns tight), the arrivals, the route grid for dials I–IV across Approach, Undertaking and Securing, the Secured and Channel points, any reward, and one or two lines of situation.

- Size `card-lg-w` × `card-lg-h`, with `card-bleed` outside the trim, `card-safe` inside it, and `radius-card` die-cut corners.
- **Band:** always `channel-teal`, with the ID and size on the left and the faction on the right.
- **Art window:** a `paper-warm` mat, 22mm tall, between the type line and the dial.
- **Dial:** four squares, I–IV, framed in `channel-teal`. The final position is filled. Tight positions carry †. The Hold position carries a small `rust` "Hold" tab. Print the dial key beneath it in the `kicker` style.
- **Routes:** a compact `RouteTable` with capability codes and numbers only (★A Wi2 Pr1) and the same `tint` zebra rows. The ★/† key repeats in the footer.
- **Points:** three columns over a `rule-table-top` rule: Secured, Channel, Reward.
- The full story and every exception stay in the rulebook's `ProgrammeEntry`. The card carries what both players must read across the table.
