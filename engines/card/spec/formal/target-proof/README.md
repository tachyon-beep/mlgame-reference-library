# Target announcement proof

The proof copies three definitions verbatim from the recovery pinned in
`spec/formal/recovery-audit/source.sha256`. In `Section1Static.tla`, line 31
defines `MinOf`. In `Section1.tla`, lines 295–297 define `AnnouncementValid`
and lines 429–439 define `DoAnnounce`. The module declares the recovered state
variable `s`, so the action uses the original primed state update.

From the repository root, run the source comparison and proof suite with the
directory containing the recovered sections and the TLAPS 1.5.0 executable.

```sh
python3 spec/formal/check_local_proofs.py "$recovery" "$tlapm"
```

For any announcement step whose records contain the fields listed in `Frame`,
the action stores the announced choices, enters the Imminent phase, records the
AnnounceTargets event, and preserves both the object store and the reveal
state. Since another announcement requires Choosing, the resulting phase
precludes an immediate second announcement. For a finite available set and a
natural requested count, a valid choice takes the whole set when its size is
at most the count. When the set is large enough, validity is equivalent to
choosing a subset of exactly the requested size.

These are local action and cardinality results. Availability, requested
counts, and instruction identity come from the supplied context. Reachability,
the scheduler's construction of that context, and revalidation or movement at
resolution are outside the proof.
