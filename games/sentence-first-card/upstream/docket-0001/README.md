# Docket 0001 proposed errata

**For the Docket maintainer.** Review the setup order, optional hold tokens, and attempt timing as three independently selectable wording corrections. A fourth, optional cross-reference concerns simultaneous private choices. Each proposal preserves the result already specified by the more detailed rule. If an existing consumer produces a different result, hold that change for the engine owner and consumer maintainer. A separate GD-04 proposal pairs John’s 1 December full-slot Rerun decision with the corresponding W10 card wording for TOWS. The issued source remains pinned. [Consumer evidence and outstanding upstream work](consumer-review.md)

## Source and status

The issued Docket PDF identifies version `0001.20261128T1215Z` and source commit `9cefae5`. *The One Who Stayed*, product 0001, typeset edition `0001.20261128T1434Z`, embeds the Docket manuscript and its serial register under the names `Docket-engine-0001.md` and `Docket-engine-register.md`. The baseline preserves the bytes of both attachments at their original relative paths. The rules match the SHA-256 printed on page 1 of Docket and page 3 of TOWS. The manifest also records the measured digest of the register. The supplied TOWS PDF has SHA-256 `b098e99f6c96c2fb4c05712178e24d0e5b81ce2845a01b78f1dfcf15fe9a1fb6`. Credit for the two original files belongs to the Machine Learning – Game Reference Library under CC BY 4.0. [Issued Docket](../../baseline/docket/card-engine-rules-0001.20261128T1215Z.pdf) · [Rules source](../../baseline/docket/source/engines/card/rules/card-engine-rules.md) · [Serial register](../../baseline/docket/source/engines/card/rules/SERIALS.md) · [SHA-256 manifest](../../baseline/SHA256SUMS) · [Library](https://github.com/tachyon-beep/mlgame-reference-library) · [Licence](https://creativecommons.org/licenses/by/4.0/)

Each proposal folder contains its reviewer note, acceptance cases and exact replacements. The generator checks the published source digest and requires exactly one match per selected edit. PR-08 retains the manuscript’s bold emphasis on “hold token”. [Patch generator](build_proposal.py)

On 30 November 2026, the initial review at `a66aeed` checked a disposable PDF-text fixture. After the TOWS edition supplied the source files later that day, each proposal and the four together passed `git apply --check --whitespace=error` on a fresh copy of the authentic Markdown. Applying each patch produced exactly its listed replacements (three setup, one hold, two attempt, one visibility). Reversing each patch restored the original bytes. A one-byte change to each test input triggered the digest check and produced no patch.

Run the combined applicability check from this repository root.

```sh
python3 upstream/docket-0001/build_proposal.py \
  baseline/docket/source/engines/card/rules/card-engine-rules.md \
  setup hold attempt visibility > /tmp/docket-0001-proposal.patch &&
git apply --check --whitespace=error --directory=baseline/docket/source /tmp/docket-0001-proposal.patch
```

Supplying one group name repeats the corresponding independent check.

The recovered register records TOWS RC2’s reconciliation against `0001.20261128T1103Z`. The supplied TOWS typeset edition pins the later `1215Z` engine on page 3. The subsequent review checked the upstream product register, matching TOWS runtime and issued paper, local Alice referee and two complete Alice traces. Each publication decision depends on the outstanding consumer cases and maintainer actions in the [consumer review](consumer-review.md). [Serial register](../../baseline/docket/source/engines/card/rules/SERIALS.md)

## Proposed changes

- [Main setup follows the prologue once](setup/proposal.md) · [exact replacements](setup/edits.json) · generator option `setup`
- [Mark a hold token only for a printed hold](hold/proposal.md) · [exact replacements](hold/edits.json) · generator option `hold`
- [Describe early endings and optional responses consistently](attempt/proposal.md) · [exact replacements](attempt/edits.json) · generator option `attempt`
- [Cross-reference the timing of private choices](visibility/proposal.md) · [exact replacements](visibility/edits.json) · generator option `visibility`
- [Resolve a hand-played Rerun at full capacity and discard it](rerun/proposal.md) · [exact replacement](rerun/edits.json) · generator option `rerun`

## Review and adoption

1. Verify the source digest and compare these passages with the version the consuming games actually pin. If the owner has already corrected a passage, record its version, host revision and rule-level verification.
2. Apply only the selected proposals on an upstream review branch. From the owning repository root, a typical review uses the following commands. Replace the absolute generator path with its actual location.

   ```sh
   python3 /path/to/upstream/docket-0001/build_proposal.py \
     engines/card/rules/card-engine-rules.md setup hold attempt \
     > /tmp/docket-0001-proposal.patch
   git apply --check /tmp/docket-0001-proposal.patch
   ```

   Add `visibility` for proposal 4. Select `rerun` separately for the GD-04 amendment to PK-07. Its [TOWS W10 companion patch](rerun/tows-w10.patch) targets the product deck in the upstream library.
3. From the owner’s consumer register, list each setting and its current engine and content pins. Against the proposed text, run the cases above for each affected rule. Compare pre/post legal action order, state, public and seat-private observations, payments, and score. Check one unaffected complete play trace per consumer, including its own setting-specific exceptions. A neutral fixture can probe hard-coded Alice labels and counts. Actual consumer evidence is required for the no-disruption decision.
4. If there is a behavior change, unresolved consumer difference or absent verification, record the open rule and affected consumers. Hold that proposal. A mechanical change goes through GD-04 with an affirmative benefit to all consumers. Verified wording errata follow AU-03, including updating affected books and pins in the same change. The owner assigns a new UTC `0001.<timestamp>` only on acceptance. Reserve serial 0002 for the tested gold candidate. Existing issued bytes stay addressable.

Quoted baseline rules and adapted rule text are credited to *Machine Learning – Game Reference Library*, Docket serial 0001. The changes proposed here concern setup, hold tokens, timing summaries and visibility wording. [Project](https://github.com/tachyon-beep/mlgame-reference-library) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
