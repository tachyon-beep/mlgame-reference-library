/**
 * RC1.0 Part Two worked examples, played through `reduce` (see ./worked-examples.ts).
 * The same scenarios are bound as vectors V-CORE-055/056/057 and AFT-VEC-040.
 */
import { describe, it } from 'vitest';
import * as ex from './worked-examples.ts';

describe('Example 1: The drowned records', () => {
  it('plays the clean five-beat line from the cycle-1 close through Dusk, Night and Aftermath', () => {
    const beats = ex.example1CleanLine();
    ex.example1Aftermath(beats.secured);
  });
  it('the boxed alternatives: two-clause concession, the faster Salvage, fail-and-withdraw', () => {
    ex.example1Alternatives(ex.example1CleanLine());
  });
});

describe('Example 2: A crowded reckoning', () => {
  it('scores the cycle-5 Aftermath simultaneously under the cap', () => ex.example2());
  it('event order, alternative cap selections and the 10/11 end check', () => ex.example2Conformance());
});

describe('Example 3: The bailiff bricks up the back stair', () => {
  it('seals and a prepared Prevent across the World Day; the Troupe answers at II and at III; World conclusion', () => ex.example3());
  it('sealing the hard Approach route keeps the other route open after tightening', () => ex.sealBeforeThreshold());
});

describe('Example 4: Anchors and vanishing help', () => {
  it("declare the grog's anchor", () => ex.example4GrogAnchor());
  it('a cancelled intervention still consumes the Hob (with and without Standing Arrangements)', () => ex.example4CancelledHob());
  it('allocation, not carrying, consumes the Stranger', () => ex.example4LuckyStranger());
  it('a compulsory Drive is not use or an intervention', () => ex.example4ReedCrownedGuest());
  it('World specialists follow their assignment', () => ex.example4SpecialistAssignment());
  it('attachments follow their hosts', () => ex.example4Attachments());
  it('reread the current panel after a break', () => ex.example4RereadAfterBreak());
  it("the anchor's target breaks first", () => ex.example4AnchorTargetBreaks());
  it('a break lifts applied suppression', () => ex.example4BreakLiftsSuppression());
  it('one Steer a Day', () => ex.example4OneSteer());
  it('Steer back, arrive again', () => ex.example4SteerBackArriveAgain());
  it('the same Guard grows; one powerful contribution', () => ex.example4GuardGrows());
  it('same name, shared benefit', () => ex.example4SharedBenefit());
  it('spend the last contingency on one result', () => ex.example4LastContingency());
});
