"""Build a reproducible offline viewer archive from the checked-out runtime."""

import argparse
from pathlib import Path
import tempfile
from zipfile import ZIP_STORED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
FOLDER = "stand-off-demo"
CORE = (
    "demo.py",
    "calibrated_lineup.py",
    "calibration.py",
    "midpoint_lineup.py",
    "scale_lineup.py",
    "scale_checkpoint.py",
    "engine.py",
    "gym_env.py",
    "workshop.py",
    "policy.py",
    "policy_packs.py",
    "spectator_policies.py",
    "external_lineup.py",
    "experiments/__init__.py",
    "experiments/external_gym/__init__.py",
    "experiments/external_gym/actor.py",
    "experiments/external_gym/exhibition_difficulty/results/benchmark.json",
    "experiments/local_checkpoint_v5/results/candidate.json",
    "experiments/policy_scale_v5/protocol.rst",
    "experiments/policy_scale_v5/results/policies.json",
    "experiments/policy_scale_v5/results/summary.json",
    "experiments/midpoint_v5/protocol.rst",
    "experiments/midpoint_v5/results/midpoints.json",
    "experiments/midpoint_v5/results/summary.json",
    "experiments/middle_v5/protocol.rst",
    "experiments/middle_v5/results/policies.json",
    "experiments/middle_v5/results/evaluation.json",
    "artifacts/policies.json",
    "artifacts/evaluation.json",
    "artifacts/evaluation-v4.json",
    "artifacts/v5/policies.json",
    "artifacts/v5/evaluation.json",
    "web/index.html",
    "web/arena.css",
    "web/arena.js",
    "web/board.js",
    "web/series.html",
    "web/series.css",
    "web/series.js",
)
GYM = (
    "gymnasium_env.py",
    "experiments/external_gym/protocol.rst",
    "experiments/external_gym/run.py",
    "experiments/external_gym/rollout.py",
    "experiments/external_gym/results/actors.json",
    "experiments/external_gym/results/evaluation.json",
    "experiments/external_gym/results/fit.json",
    "experiments/external_gym/height_input/results/ablated.json",
    "experiments/external_gym/training_stages/results/midpoint.json",
    "experiments/external_gym/training_stages/results/evaluation/summary.json",
)

START = """Stand-Off offline demo
======================

Extract the whole archive. Open a terminal in the stand-off-demo folder and run

    python3 demo.py --lineup scales

Open the printed address in a browser on the same laptop. Expand Compare live
openings and choose Veteran ×0. B1 walks to East quay. Where would you
send B1 next? Open Available actions to explore the routes. Choose a move,
Hold or Aim under Your prediction and press Step to compare with B1.
Choose Veteran ×1 to play the other policy from that same position. If you
continue to decision ten, the same picker is available while paused in Match
setup. Each choice starts a new game at the shared opening.

Both games run live. The board, fighters and rules are identical. Only the
opposing policy’s weights change. In Inspect decision, compare the chances
the two policies gave the same action. At ×1, How the actions scored shows
which measured features favoured one route over the other. To keep the
model fixed, choose Veteran ×1 · different seed. B1 reaches the same quay.
Predict its route and press Step.

For an unfamiliar game, clear the seed and start a new fight. Pause and open
Available actions → Predict next action to choose the next fighter and action.
Step reveals what the team actually did. When a live fight ends in Presenter
view, choose Save replay to keep it before moving to the next opponent.
Keep the same seed and Reference
side to compare two policies from the same opening. Use the Reference deployment
selector to swap the teams for the next fight. Match series uses both
deployments. Stop the server with Ctrl+C. The launcher first tries port 8000
and chooses a free port if it is busy.

The five Veteran settings multiply its weights by 0, 0.25, 0.5, 0.75 or 1.
They won 4.1%, 17.4%, 30.0%, 39.8% and 42.9% of their fixed-board games
against Reference. Each setting played 1,024 games across both seats. The
five-step result applies to the presentation arena. On the pooled Workshop
layouts the last increase was uncertain.

To try a difficulty calibrated for one outright opponent win in four, run

    python3 scale_checkpoint.py experiments/middle_v5/results/policies.json --policy-key veteran --scale 0.35 --output veteran-035.json
    python3 demo.py --add-opponent Calibrated veteran-035.json

Choose Calibrated in Match setup. With Reference west, seed 856240000 sends
B1 to Sump on decision nine. The first calibration, ×0.40, missed the target
band. On fresh seeds, ×0.35 won 1,019 of 4,096 games against Reference across
both deployments (24.88%, paired 95% interval 23.56–26.17%). Draws count
separately. This measurement applies to this Reference and presentation board.

To compare two ways to set difficulty, keep this lineup and choose Regular,
then Calibrated. Use Reference west and seed 3409217000 for both. At decision
18 Regular shoots and Calibrated aims. Open Inspect decision on the shot to see
Regular’s 34.2% chance of choosing it and its 50% chance to hit.
Across 1,024 seeds and both deployments,
the two settings had equivalent win, draw and loss rates within the study’s
five-percentage-point margin on this board against Reference.

To test that checkpoint yourself against Reference on 2,048 fresh seeds, run

    python3 demo.py --add-opponent Calibrated veteran-035.json --calibrate Calibrated --seed 890361000 --seeds 2048 --target-band 0.21 0.29 --output calibration.json

Each seed plays two games, with Reference once in each deployment. Read the
opponent wins, draws and losses and the outright win rate in calibration.json.
Its 95% interval uses a conservative bound on paired seeds. The target is
confirmed only when the whole interval fits in 21% to 29%. Keep a new seed
range for testing after you change a checkpoint or choose a new target.
Open the report's fixture URL on the same local lineup to watch a measured
game. The registered experiment above used a paired bootstrap interval.

To try the Rookie, Regular and Veteran lineup, run

    python3 demo.py

To try the same method on an existing checkpoint, scale one entry into a new file.

    python3 scale_checkpoint.py experiments/local_checkpoint_v5/results/candidate.json --scale 0.5 --output half-candidate.json
    python3 demo.py --add-opponent Full experiments/local_checkpoint_v5/results/candidate.json --add-opponent Half half-candidate.json

Choose Full and Half from the same opponent picker. Keep seed 11 and
Reference west for both games to compare their second decisions.
Use --policy-key to select an entry from a pack containing several models.
Scaling a linear policy needs only Python. The Gym actor format needs NumPy.
Measure the new matchup with Match series before assigning it a difficulty label.

To compare five levels made from separate trained checkpoints and their averages, run

    python3 demo.py --lineup midpoints

Lower midpoint averages Rookie and Regular. Upper midpoint averages Regular
and Veteran. Both new policies use the same game rules and required no further training. Pick any
opponent for a live match, or compare two in Match series. On the fixed board,
opponent wins against Reference ranged from 6.0% for Rookie to 44.4% for Veteran
in 1,024 games per opponent. Each midpoint fell between its neighbors.
For a visible example, compare Regular and Upper midpoint on seed 876430005
with Reference west. Start & step, then Step. B1 takes the stairs with Regular
and walks to the barricade with Upper midpoint.

To try the optional model trained to win outright, start the viewer with

    python3 demo.py --checkpoint experiments/local_checkpoint_v5/results/candidate.json

Leave Reference west and compare Local checkpoint and Veteran on seed
3970000002. The candidate wins and Veteran draws. Repeat on 3970000000
to see the candidate lose a game that Veteran wins. Across 2,048 games per
opponent against Reference on this board, the candidate won 67.72% and
lost 19.14%. Veteran won 43.60% and lost 7.67%.

To keep that candidate team fixed while changing the difficulty of its
opponents, start the viewer with

    python3 demo.py --reference-checkpoint experiments/local_checkpoint_v5/results/candidate.json

Choose Rookie, Regular or Veteran. Match series measures these new pairings.
Expand First different decisions and follow either Inspect decision link.
Click Play to decision to run that battle live and pause on the chosen action.

With the default lineup, Try Veteran's openings offers three live examples:
Select an opening and choose Start & step. Hold position happens on the first
decision. For Stairs or Ladder, press Step once more to see B1 climb.
Find a moment can also locate a shot attempt (including misses and blind fire), stairs,
a ladder or a Hold with a move available during a fresh game.

In Match series, Download results saves the finished fixtures and model
identities. To verify an exported series from the default lineup, run

    python3 demo.py --verify-series results.json

To run a two-seed comparison without opening a browser, use

    python3 demo.py --lineup midpoints --series regular upper_midpoint --seed 876430005 --seeds 2 --output series.json

Launch the same lineup, open Match series and choose Open results to verify and
inspect the exported games. You can resume a partial export from its next seed.
For custom matchups, also supply the original checkpoint options.

For a live two-decision comparison, leave Reference west, enter seed
641000021 and choose Rookie. Click Start & step and then Step. B1 takes aim.
Repeat with Regular and B1 takes the stairs. On seed 641000020, Regular B2
takes aim while Veteran B2 takes the ladder. Inspect decision shows the
probability each model assigned to its legal choices.

Python 3.10 or newer runs the default tiers with its standard library.
On Windows, use py -3 in place of python3. To choose a different local port,
run python3 demo.py --port 8765 and open http://127.0.0.1:8765.
The default rules are v5. Run python3 demo.py --lineup legacy for the original
Rookie and Veteran evaluation. For historical tier matches use --rules-version 3
or --rules-version 4.

Pause a live presentation-arena game and use Link to this decision to open
the same moment in a fresh tab. Play to the indicated decision on that tab.
A localhost link requires the matching server on your own machine.
Save replay captures all decisions played so far. Open replay verifies and
displays a saved match, including a partial game. Pause at any played decision
and choose Inspect decision → Save observation to download the acting team’s
feature matrix and legal-action mask. For a recording with embedded weights and
the same rules version, Compare policies here also scores an installed model
at that decision, including a different checkpoint with the same name.
To play a complete seeded
match and verify its new replay file from the terminal, run

    python3 demo.py --play veteran --seed 42 --output fight.json
    python3 demo.py --verify fight.json

Linear tier replays need only Python. A Gym network replay embeds its own
weights and needs NumPy in the Python environment used for verification, even
when opened from the tiers viewer. Have NumPy ready before going offline.
"""

GYM_OPENING = """Live Gym exhibition
===================

Extract the whole archive and open a terminal in the stand-off-demo folder.
With NumPy installed, run

    python3 demo.py --lineup exhibition

Open the printed address. Under Compare live openings, choose Veteran ×0.
B1 reaches East quay. Predict its next action and press Step. Repeat with
Veteran ×1. Then try Veteran ×1 · different seed to keep the opponent fixed
and draw its move again. To watch a fresh match, clear the seed and start a fight.
Each setting faces the same trained Gym player on the same arena.

The following walkthrough uses the standard Reference player and Python's
standard library.

"""

GYM_START = """
This archive also includes the frozen Gym lineup. With NumPy already available
(tested with 2.5.5), start it with

    python3 demo.py --lineup gym

Open Compare before and after training. Choose Before training, then After
3,072 games. Each checkpoint plays its first decision live from the same
position, with Reference west. Gymnasium is optional for spectators.

To try three difficulties from one training run, keep the trained player
fixed and change the opponent's saved weights. Launch this optional setup:

    python3 demo.py --lineup training-stages

Select Initial weights, Halfway or Trained weights. They represent 0, 1,536
and 3,072 training games. Match setup shows each checkpoint's training age
and game counts. On 2,048 matched seeds played from both sides, these
opponents won 1.86%, 9.25% and 14.92% outright against this player.
In Match setup open Compare training stages and choose a checkpoint. The
viewer plays 21 live decisions on the same seed, then pauses. Choose what
you think the opponent will do and press Step. Try another checkpoint to
compare its decision from the same position.

To watch one trained player choose two different routes, run

    python3 demo.py --lineup exhibition

Select Veteran ×0 and keep Reference west. Enter seed 131736972230440 and
choose Start & step. A1 reaches West quay. Predict its next route, then Step.
Repeat on seed 58728128733119, stepping to decision three to reach the quay.
Both games offer A1 the same five actions at the same probabilities. One
more Step shows which route A1 takes. In Inspect decision, open How the
actions scored to compare the played move with the other route.

With this Gym player, Match setup shows the opponent's win rate over 2,048
games per setting on this board. Veteran won 3.56% at ×0 and 38.67% at ×1.
The measured increase from ×0.75 to ×1 was uncertain. In Compare live
openings, choose Veteran ×0. When B1 reaches East quay, pick its next action
and press Step. Repeat with Veteran ×1. Both start with Reference west and
seed 3417164000. Inspect decision shows how likely the chosen route was.

To compare two checkpoints you supply against the same Reference, run

    python3 scale_checkpoint.py experiments/external_gym/results/actors.json --policy-key 516101:trained --scale 0.5 --output gym-half.json
    python3 demo.py --add-opponent linear-half experiments/policy_scale_v5/results/policies.json 0.5 --add-opponent gym-half gym-half.json

Use seed 1024 with Reference west. At decision one linear-half moves B1 to
East quay and gym-half holds. Under Inspect decision, choose the other model
to compare both choices using the original draw.

Open Match series to play both opponents from both deployments. At seed 11
their native samplers give different first steps, but the two policies choose
the same step when either random draw is held fixed.

Does the player use height when choosing a route?
-------------------------------------------------

Load the trained player and a copy with its direct height input switched off:

    python3 demo.py --lineup exhibition --add-opponent NoHeight experiments/external_gym/height_input/results/ablated.json 516101:trained

Select Veteran ×0, Reference east and seed 974830023. Choose Start & step,
then step to decision 4. B1 takes the stairs to East platform. Open Inspect
decision and choose NoHeight in Compare policies here. With the same draw,
B1 would walk to East barricade. The two networks assign the platform move
24.0% and 19.4% respectively. Every other model input stays available.
Open How the draw picked a move. The same white tick falls inside the stairs
range for Reference and inside the barricade range for NoHeight. The ranges
follow the game's legal action order.

Train your own copy of the Gym actor
-----------------------------------

The full fit plays 9,216 games: 3,072 for each of three independently
initialized teams. Evaluation plays another 4,608 games on 16 held-out
layouts. These commands use two workers with one numerical-library thread
each. For a one-game installation check, run the rollout below first.

From the extracted stand-off-demo directory, use a Python environment with
Gymnasium and NumPy. The registered run used Python 3.14, Gymnasium 1.4.0
and NumPy 2.5.5. To install the dependencies in an active virtual
environment before going offline, run

    python3 -m pip install gymnasium==1.4.0 numpy==2.5.5
    python3 -m experiments.external_gym.rollout --opponent reference --seed 4321

To replay a live exhibition in Gymnasium, match the player's replica and
stage, match seed, player side (west 0, east 1), and opponent ID. For the
five Veteran settings use scale_0, scale_25, scale_50, scale_75 or scale_100.

    python3 -m experiments.external_gym.rollout --replica 516101 --stage trained --seed 28088854854744 --side 0 --opponent scale_25

To replay the Halfway opponent from --lineup training-stages, supply the
opposing model's pack and key separately from the player. The JSON names
both models. Compare match_decisions with the viewer timeline.
learner_decisions counts the player's choices and episode_return is its result.
final_round and reason identify the ending.

    python3 -m experiments.external_gym.rollout --seed 3678500002 --side 0 --opponent-checkpoint experiments/external_gym/training_stages/results/midpoint.json --opponent-key 516101:trained

To inspect a decision from the viewer, use Inspect decision → Save observation.
Pass the downloaded filename to the scorer. Each row names one legal action
with its checkpoint probability. The arrow marks a fresh sample.

    python3 -m experiments.external_gym.rollout --observation decision.json --show-actions

For an assisted recovery, launch python3 demo.py --lineup scales. Choose
Veteran ×0.75, Reference east and seed 3568180008. Save the observation at
decision 74. Run the scorer above with --stage initial and --stage trained
to compare the probabilities assigned to the same two visible dice.

To train your own team from a different initialization, choose a replica seed
and a new directory. The seed identifies both the initial and trained stages.
Evaluate the team on held-out layouts, then watch it play the five Veteran
settings on the fixed presentation board.

    python3 -m experiments.external_gym.run fit --replica-seed 730101 --workers 2 --output my-team
    python3 -m experiments.external_gym.run evaluate --workers 2 --output my-team
    python3 demo.py --lineup scales --reference-checkpoint my-team/actors.json --reference-key 730101:trained

To change how the team learns, open experiments/external_gym/run.py.
Learner.update() applies gradients to the weights. For example, halve its
learning rate and run fit again in a fresh output directory. To change how
episode rewards contribute to the gradient, edit batch_gradient().

Gymnasium accepts any controller that returns a legal slot from action_mask.
For direct viewer import, keep the supplied MaskedActor in actor.py and its
actors.json export. The viewer scores each legal action's 32 features with
16 tanh hidden units and one output, then samples from the masked softmax.
It also supports the project's linear checkpoint format. A different network
or sampling rule needs a corresponding viewer adapter to reproduce its play.

To choose the training arena, add --training-layout 27781000 to the fit
command and use a new output directory. Repeat --training-layout with a
different Workshop-v1 layout ID for each board in a bank. The fit records
the IDs in fit.json. Evaluation uses its own reserved IDs, and the live
viewer still uses the fixed presentation board.

To play the same game in Gymnasium with your newly trained team, supply
its file and replica ID to the rollout command. Use the opponent, side and
seed from the viewer. For example:

    python3 -m experiments.external_gym.rollout --checkpoint my-team/actors.json --replica 730101 --stage trained --opponent scale_50 --side 0 --seed 944720000

Match model_sha256 to the player fingerprint in Match setup. The separate
checkpoint_sha256 identifies the entire file, shared by all its stages.

For this replica, try Veteran ×0.5 with the player west and seed 944720000.
At decision 12 trained A2 shoots B1. Launch the same command with
730101:initial to see A2 aim in the same position. Both teams' previous
eleven actions agree. Inspect decision shows that the probability of choosing
the shot changed from 21.4% to 67.1% under the two player checkpoints.

To reproduce the three published teams, keep the default replica seeds:
Fit saves initial and trained weights together in actors.json and records the
training run in fit.json. Evaluate reads both files and writes evaluation.json.

    python3 -m experiments.external_gym.run fit --workers 2 --output my-gym-run
    python3 -m experiments.external_gym.run evaluate --workers 2 --output my-gym-run

To watch the new model, load the initial and trained stages from that file.
Both play the same Reference. Select Before or After in Match setup and use
the same seed and Reference deployment for both.

    python3 demo.py --add-opponent Before my-gym-run/actors.json 516101:initial --add-opponent After my-gym-run/actors.json 516101:trained

To make a less concentrated version of your trained policy and compare the
two settings in Match series, use

    python3 scale_checkpoint.py my-gym-run/actors.json --policy-key 516101:trained --scale 0.5 --output my-gym-run/half.json
    python3 demo.py --add-opponent Full my-gym-run/actors.json 516101:trained --add-opponent Half my-gym-run/half.json

The other two replica keys start with 516103 and 516107. The registered
schedule is in experiments/external_gym/protocol.rst. The released fit,
actors and evaluation files are in experiments/external_gym/results.
"""

CORE_START = """
For live Initial weights and Trained weights games, use the archive built
with --include-gym and a Python environment with NumPy. This archive supports
verification of their embedded replays when NumPy is available.
"""


def build_bundle(output, *, include_gym=False):
    """Package an explicit allowlist. Fixed metadata and stored bytes avoid codec variation."""
    output = Path(output)
    if output.suffix.lower() != ".zip":
        raise ValueError("Choose an output filename ending in .zip")
    sources = CORE + (GYM if include_gym else ())
    files = {name: (ROOT / name).read_bytes() for name in sources}
    files["START-HERE.txt"] = (
        (GYM_OPENING + START + GYM_START) if include_gym else (START + CORE_START)
    ).encode("utf-8")
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        archive = Path(scratch) / "bundle.zip"
        with ZipFile(archive, "w") as bundle:
            for name, content in sorted(files.items()):
                entry = ZipInfo(f"{FOLDER}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, content, compress_type=ZIP_STORED)
        archive.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--include-gym",
        action="store_true",
        help="include the before/after network lineup, Gymnasium adapter and registered trainer",
    )
    parser.add_argument(
        "--output", type=Path, required=True, help="destination .zip file"
    )
    args = parser.parse_args()
    try:
        build_bundle(args.output, include_gym=args.include_gym)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Could not build bundle: {exc}\n")
    print(args.output)


if __name__ == "__main__":
    main()
