# Docket 0001 proposed errata

**For the Docket maintainer.** Review the setup order, optional hold tokens, and attempt timing as three independently selectable wording corrections. A fourth, optional cross-reference concerns simultaneous private choices. Each proposal preserves the result already specified by the more detailed rule. If an existing consumer produces a different result, hold that change for the engine owner and consumer maintainer. These are proposals against the issued version.

## Source and status

The issued PDF identifies version `0001.20261128T1215Z`, source commit `9cefae5`, source path `engines/card/rules/card-engine-rules.md`, register `engines/card/rules/SERIALS.md` and source SHA-256 `184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9`. The PDF byte hash starts `f78ec954a575`. The pinned Markdown, current consumer register, and other games’ fixtures were unavailable in the reviewed materials. The owning project link in the Alice credits did not return a matching source through the connected GitHub repository. Cross-game compatibility and applicability to the original Markdown remain unverified. [Issued rules](../../baseline/docket/card-engine-rules-0001.20261128T1215Z.pdf)

Each proposal folder contains its reviewer note, acceptance cases and an independent set of exact replacements. The companion script can produce an ordinary Git patch once the maintainer supplies the matching Markdown. It checks the published source digest before generating output. It requires a unique text match for every selected passage and stops if original Markdown markup prevents a match. In that case, apply the numbered edits manually and preserve the original formatting and links. [Patch generator](build_proposal.py)

All seven original passages matched the independently extracted rule bodies. In a disposable PDF-text fixture, each proposal and the four together produced a diff that passed `git apply --check`. The command rejected the issued PDF as input because the source digest identifies the Markdown. Checks against the owner’s actual Markdown and the other games remain open.

## Proposed changes

- [Main setup follows the prologue once](setup/proposal.md) · [exact replacements](setup/edits.json) · generator option `setup`
- [Mark a hold token only for a printed hold](hold/proposal.md) · [exact replacements](hold/edits.json) · generator option `hold`
- [Describe early endings and optional responses consistently](attempt/proposal.md) · [exact replacements](attempt/edits.json) · generator option `attempt`
- [Cross-reference the timing of private choices](visibility/proposal.md) · [exact replacements](visibility/edits.json) · generator option `visibility`

## Review and adoption

1. Verify the source digest and compare these passages with the version the consuming games actually pin. If the owner has already corrected a passage, record its version, host revision and rule-level verification.
2. Apply only the selected proposals on an upstream review branch. From the owning repository root, a typical review uses the following commands. Replace the absolute generator path with its actual location.

   ```sh
   python3 /path/to/upstream/docket-0001/build_proposal.py \
     engines/card/rules/card-engine-rules.md setup hold attempt \
     > /tmp/docket-0001-proposal.patch
   git apply --check /tmp/docket-0001-proposal.patch
   ```

   Add `visibility` to the generator arguments to include proposal 4. Each option may also be reviewed alone.
3. From the owner’s consumer register, list each setting and its current engine and content pins. Against the proposed text, run the cases above for each affected rule. Compare pre/post legal action order, state, public and seat-private observations, payments, and score. Check one unaffected complete play trace per consumer, including its own setting-specific exceptions. A neutral fixture can probe hard-coded Alice labels and counts. Actual consumer evidence is required for the no-disruption decision.
4. If there is a behavior change, unresolved consumer difference or absent verification, record the open rule and affected consumers. Hold that proposal. A mechanical change goes through GD-04 with an affirmative benefit to all consumers. Verified wording errata follow AU-03, including updating affected books and pins in the same change. The owner assigns a new UTC `0001.<timestamp>` only on acceptance. Reserve serial 0002 for the tested gold candidate. Existing issued bytes stay addressable.

Quoted baseline rules and adapted rule text are credited to *Machine Learning – Game Reference Library*, Docket serial 0001. The changes proposed here concern setup, hold tokens, timing summaries and visibility wording. [Project](https://github.com/tachyon-beep/mlgame-reference-library) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
