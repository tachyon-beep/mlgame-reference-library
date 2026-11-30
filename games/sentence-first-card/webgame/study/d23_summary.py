"""Produce a readable, denominator-explicit summary of an audited D23 pilot."""

from collections import Counter
import json
from zipfile import ZipFile


def end_label(ending, winner):
    if not ending:
        return winner.title()
    reason = ending["data"].get("reason")
    if reason == "wake_up":
        return f"Wake Up Early; {winner.title()} wins"
    return f"Chapter {ending['chapter']}, {winner.title()}"


def write_summary(report, directory):
    games = report["games"]
    complete = [g for g in games if g["status"] == "complete"]
    lines = [
        "# D23 row I · Sol and Terra pilot",
        "",
        f"{len(complete)} of 16 scheduled games finished and passed the replay audit. "
        "Each deal was assigned to the control and Lessons 1 candidate with both seat assignments. "
        "The unit of independent replication is the deal.",
        "",
        "| Deal | Game | Stock | Alice | Score (Alice–Wonderland) | Ending | Row I offers | Chosen | Indispensable pair | Calls |",
        "|---:|---:|---|---|---|---|---:|---:|---:|---:|",
    ]
    if len(complete) == 16:
        lines[4:4] = ["The 16-game decision and the seven actual target choices are "
                      "documented in the [interpretation](interpretation.md).", ""]
    for game in games:
        edition = game["edition"][-5:]
        alice = game["alice"].split("-")[-1].title()
        prefix = f"| {game['block']} | {game['game']:02} | {edition} | {alice} |"
        if game["status"] != "complete":
            lines.append(f"{prefix} — | {game['status']} | — | — | — | — |")
            continue
        archive = directory / f"game-{game['game']:02d}" / "analysis.zip"
        with ZipFile(archive) as z:
            events = [json.loads(line) for line in z.read("events.jsonl").splitlines()]
            ending = next((e for e in reversed(events) if e["kind"] == "ending"), None)
        m = game["metrics"]
        score = game["verified"]["scores"]
        lines.append(
            f"{prefix} {score['alice']}–{score['wonderland']} | "
            f"{end_label(ending, game['verified']['winner'])} | "
            f"{len(m['offers'])} | {m['selected']} | {m['indispensable']} | "
            f"{game['measured']['decisions']} |"
        )

    lines.extend([
        "",
        "An offer counts once in a Chapter when Alice can choose D23 on row I. "
        "The numerator counts those offers followed by at least one successful stage requiring "
        "both visitors' contributions in the recorded allocation. An unselected offer stays in the denominator. "
        "A dash means the game has no verified result yet.",
        "",
        "| Stock | Sol plays | Finished | Offers | Bypassed | Unresolved | Indispensable / offers | Indispensable / visits |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for g in report["groups"]:
        needed = g["indispensable"]
        lines.append(
            f"| {g['edition'][-5:]} | {g['sol_as'].title()} | {g['completed']} | "
            f"{g['eligible']} | {g['bypassed']} | {g['unresolved']} | "
            f"{needed}/{g['eligible']} | {needed}/{g['selected']} |"
        )

    matched = report["paired_diagnostics"]
    n = matched["shared_opportunities"]
    paired_text = (
        f"Among {n} matched eligible Chapters Alice selected the control "
        f"{matched['control_selected']} times and the candidate {matched['candidate_selected']} times. "
        f"The 20-percentage-point avoidance screen {'tripped' if matched['avoidance_flag'] else 'did not trip'}."
        if n else
        "No Chapter in a completed matched pair has yet offered this row in both versions. "
        "The 20-percentage-point avoidance comparison therefore has no denominator."
    )
    if matched["whole_game_screen_complete"]:
        collapse = matched["collapse_flags"]
        whole_game = (
            f"The whole-game collapse screen flagged {', '.join(p['seat'] for p in collapse)}."
            if collapse else "Neither seat met the preregistered whole-game collapse criterion."
        )
    else:
        whole_game = "The four-deal whole-game collapse screen awaits all eight paired comparisons."
    lines.extend(["", paired_text + " Two games match on deal, Chapter and model assignment. "
                  "Subsequent play can produce different board states in the same Chapter. " + whole_game])
    lines.extend([
        "",
        "The control is 0001.20261130T0444Z. The candidate is 0001.20261130T1258Z. "
        "Each uses Docket 0001.20261128T1215Z and referee 1007Z. "
        "For the prepared mechanism and printed change, see [the study protocol](../d23-pilot.md).",
        "",
        "| Deal | Audited games | Matching main deal in all four | Calls | Model seconds | Input tokens | Cached input | Output tokens |",
        "|---:|---:|---|---:|---:|---:|---:|---:|",
    ])
    for block in report["blocks"]:
        completed = [g["measured"] for g in complete if g["block"] == block["block"]]
        tokens = sum((Counter(g["tokens"]) for g in completed), Counter())
        lines.append(
            f"| {block['block']} | {len(completed)} | "
            f"{'yes' if block['same_deal_confirmed'] else 'pending'} | "
            f"{sum(g['decisions'] for g in completed):,} | "
            f"{sum(g['model_latency_seconds'] for g in completed):,.1f} | "
            f"{tokens['inputTokens']:,} | {tokens['cachedInputTokens']:,} | {tokens['outputTokens']:,} |"
        )
    lines.extend([
        "",
        "Model seconds sum elapsed waiting time for each request across concurrent games. "
        "Input includes cached input. Counts come from model receipts. No monetary bill is available from this runtime.",
        "",
        "Each completed game directory contains the issued analysis ZIP and the compressed, "
        "seat-specific decision transcript. [Study data](study.json) includes the raw denominators, "
        "main-deal hashes, archive hashes, incomplete attempts and registered assignments.",
    ])
    (directory / "README.md").write_text("\n".join(lines) + "\n")
