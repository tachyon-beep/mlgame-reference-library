"""Measure when sampled actions first diverge using the viewer's real series fixtures."""

from pathlib import Path
from statistics import median

from demo import lineup_for, play_fixture


def main():
    root = Path(__file__).resolve().parents[3]
    actors = root / "experiments/external_gym/results/actors.json"
    midpoint = Path(__file__).parent / "results/midpoint.json"
    models, _ = lineup_for(5, "gym", reference_checkpoint=actors, reference_key="516101:trained",
                           add_opponents=[("Halfway", midpoint, "516101:trained")])
    for pair in (("initial", "Halfway"), ("Halfway", "trained"), ("initial", "trained")):
        decisions = []
        for seed in range(3965290000, 3965290064):
            fixture = play_fixture(models, list(pair), seed, rules_version=5)
            for difference in fixture["first_differences"]:
                if difference is not None:
                    decisions.append(difference["decision"])
        print(*pair, "different:", len(decisions), "of 128; by decision 5:",
              sum(n <= 5 for n in decisions), "before decision 22:", sum(n < 22 for n in decisions),
              "median when different:", median(decisions) if decisions else "none")


if __name__ == "__main__":
    main()
