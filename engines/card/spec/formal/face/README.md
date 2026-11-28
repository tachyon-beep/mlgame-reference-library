# Remembering the origin of a facedown attacker card

The original Section8MC.tla:95 attempted to change the face field of an event record that lacked it. The [new check](FaceOriginMC.tla) supplies complete event records to the recovered operators. It compares two printed fronts and two public origins. A card installed facedown exposes the installation, its order and its authorizing ability. A formerly faceup card also exposes its previously visible identity. An event with the wrong origin, a faceup install claimed to be facedown, or a reversed prior-knowledge flag fails the recording predicate. The public projection masks the newly installed card's identity even when a scratch input record carries its title alongside a false prior-knowledge flag.

On 24 November 2026 TLC 2.19 (v1.7.4) passed the [configuration](FaceOriginMC.cfg) with eight generated states, four distinct, depth one and an empty queue. No warning was emitted. Run with the original recovered modules staged as in the [installation check](../install/README.md), using FaceOriginMC for the configuration and module.

This repairs the negative test locally. The archived test remains available. The new case checks the event record and its public projection with supplied object and history data, leaving live generation of the event and other observation channels open.
