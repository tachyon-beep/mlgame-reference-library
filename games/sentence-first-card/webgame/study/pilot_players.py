"""Isolated ephemeral text-only Codex seats for a preregistered playtest."""

import json
from pathlib import Path
import subprocess
import time

SOL = "gpt-6.2-sol"
TERRA = "gpt-6.1-terra"
INSTRUCTIONS = (
    "You are one player in Sentence First. Play your assigned seat to win. "
    "Use only the public reference and your own observations and legal choices supplied here. "
    "Read each position and return precisely one offered action ID in the JSON field action. "
    "Wake Up Early voluntarily concedes the whole game. Submit one choice per turn. "
    "You have no tools, external information, or access to the other player's history."
)
SCHEMA = {
    "type": "object",
    "properties": {"action": {"type": "string"}},
    "required": ["action"],
    "additionalProperties": False,
}


class CodexSeats:
    def __init__(self, isolated_cwd):
        flags = (
            "shell_tool",
            "unified_exec",
            "apps",
            "multi_agent",
            "multi_agent_v2",
            "view_image",
            "image_generation",
            "memories",
            "code_mode_host",
        )
        args = ["codex", "app-server", "--stdio", "-c", 'web_search="disabled"']
        for flag in flags:
            args.extend(["--disable", flag])
        self.cwd = str(Path(isolated_cwd).resolve())
        self.process = subprocess.Popen(
            args,
            cwd=self.cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        self.next_id = 0
        self.call(
            "initialize",
            {
                "clientInfo": {"name": "sentence-first-study", "version": "1"},
                "capabilities": {"experimentalApi": True},
            },
        )
        self.send({"method": "initialized"})

    def send(self, payload):
        self.process.stdin.write(json.dumps(payload) + "\n")
        self.process.stdin.flush()

    def receive(self):
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("Codex transport closed")
        event = json.loads(line)
        if "method" in event and "id" in event:
            raise RuntimeError("Seat requested a tool or approval")
        method = event.get("method")
        if method in ("model/rerouted", "error"):
            raise RuntimeError(f"Invalid model turn: {event}")
        if method in ("item/started", "item/completed"):
            item = event["params"]["item"]
            if item["type"] not in {
                "userMessage",
                "agentMessage",
                "reasoning",
                "contextCompaction",
            }:
                raise RuntimeError(f"Seat attempted non-text operation: {item['type']}")
        return event

    def call(self, method, params):
        self.next_id += 1
        self.send({"id": self.next_id, "method": method, "params": params})
        while True:
            event = self.receive()
            if event.get("id") == self.next_id:
                if "error" in event:
                    raise RuntimeError(str(event["error"]))
                return event["result"]

    def seat(self, model):
        if model not in {SOL, TERRA}:
            raise ValueError("Unregistered player model")
        result = self.call(
            "thread/start",
            {
                "model": model,
                "allowProviderModelFallback": False,
                "cwd": self.cwd,
                "ephemeral": True,
                "approvalPolicy": "never",
                "sandbox": "read-only",
                "dynamicTools": [],
                "selectedCapabilityRoots": [],
                "developerInstructions": INSTRUCTIONS,
                "config": {
                    "model_reasoning_effort": "low",
                    "mcp_servers": {},
                    "web_search": "disabled",
                    "project_doc_max_bytes": 0,
                },
            },
        )
        if result["model"] != model:
            raise RuntimeError("Unrequested model selected")
        return result["thread"]["id"]

    def choose(self, thread_id, packet):
        started = time.monotonic()
        turn = self.call(
            "turn/start",
            {
                "threadId": thread_id,
                "effort": "low",
                "input": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            packet, ensure_ascii=False, separators=(",", ":")
                        ),
                    }
                ],
                "outputSchema": SCHEMA,
            },
        )
        turn_id = turn["turn"]["id"]
        answer, usage = None, None
        while True:
            event = self.receive()
            method, params = event.get("method"), event.get("params", {})
            if params.get("threadId") != thread_id:
                continue
            if method == "item/completed" and params["item"]["type"] == "agentMessage":
                answer = params["item"]["text"]
            if method == "thread/tokenUsage/updated":
                usage = params["tokenUsage"]["last"]
            if method == "turn/completed" and params["turn"]["id"] == turn_id:
                if params["turn"]["status"] != "completed":
                    raise RuntimeError(
                        str(params["turn"].get("error") or params["turn"]["status"])
                    )
                break
        return answer, {
            "turn": turn_id,
            "thread": thread_id,
            "tokens": usage,
            "latency_seconds": round(time.monotonic() - started, 3),
        }

    def close(self):
        self.process.terminate()
        self.process.wait(timeout=15)
