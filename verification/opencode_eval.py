#!/usr/bin/env python3
"""Generate a program with a real OpenCode agent; verify actual skill tool use.

This runner does not execute generated code or expose GigaChat credentials to
OpenCode. Run reviewed generated code separately with runtime credentials.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path


def check_skill_use(events: list[dict], skills_root: Path, required: list[str]) -> dict:
    loaded = {}
    references = []
    for event in events:
        part = event.get("part", {})
        state = part.get("state", {})
        if state.get("status") != "completed":
            continue
        if part.get("tool") == "skill":
            name = state.get("input", {}).get("id", "")
            if (skills_root / name / "SKILL.md").is_file():
                expected = str(skills_root / name)
                if "Base directory for this skill: " + expected not in state.get(
                    "output", ""
                ):
                    raise ValueError(f"skill {name} loaded from a different source")
                loaded[name] = expected
        if part.get("tool") == "read":
            path = state.get("input", {}).get("path", "")
            if "/references/" in path:
                references.append(path)
    missing = [
        name
        for name in required
        if name not in loaded
        or not any(
            path.startswith(str(skills_root / name) + "/references/")
            for path in references
        )
    ]
    if missing:
        raise ValueError(f"required skill body/reference not used: {missing}")
    return {"loaded": loaded, "references_read": references}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--server", required=True, help="already running local OpenCode server URL"
    )
    parser.add_argument(
        "--model", required=True, help="provider/model; catalog price must be zero"
    )
    parser.add_argument("--task", type=Path, required=True)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument(
        "--skills-root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--require-skill", action="append", required=True)
    parser.add_argument("--timeout", type=int, default=420)
    args = parser.parse_args()
    root = args.work_dir.resolve()
    skills_root = args.skills_root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    skill_ids = sorted(p.parent.name for p in skills_root.glob("*/SKILL.md"))
    if not set(args.require_skill).issubset(skill_ids):
        raise ValueError("requested skill is absent from this source")
    config = {
        "skills": [str(skills_root)],
        "snapshots": False,
        "permissions": [
            {"action": "skill", "resource": "*", "effect": "deny"},
            *[
                {"action": "skill", "resource": name, "effect": "allow"}
                for name in skill_ids
            ],
        ],
    }
    config_file = root / "opencode.json"
    if config_file.exists() and json.loads(config_file.read_text()) != config:
        raise ValueError("choose a fresh workspace; existing OpenCode config differs")
    config_file.write_text(json.dumps(config, indent=2) + "\n")
    headers = {"Content-Type": "application/json"}
    password = os.environ.get("OPENCODE_PASSWORD")
    if password:
        headers["Authorization"] = (
            "Basic " + base64.b64encode(("opencode:" + password).encode()).decode()
        )

    def api(path: str, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        request = urllib.request.Request(
            args.server.rstrip("/") + path, data=data, headers=headers
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)

    query = urllib.parse.urlencode({"location[directory]": str(root)})
    provider_id, model_id = args.model.split("/", 1)
    for attempt in range(10):
        models = api("/api/model?" + query)["data"]
        matches = [
            m for m in models if m["id"] == model_id and m["providerID"] == provider_id
        ]
        if matches and matches[0].get("cost"):
            break
        time.sleep(0.3)
    else:
        raise ValueError(
            "model unavailable or price unknown; initialize the server catalog and retry"
        )
    price = matches[0]["cost"]
    if any(
        band.get("input", 1) != 0
        or band.get("output", 1) != 0
        or any(v != 0 for v in band.get("cache", {}).values())
        for band in price
    ):
        raise ValueError("this evaluation runner permits zero-price models only")
    effective = {}
    for attempt in range(10):
        discovered = api("/api/skill?" + query)["data"]
        effective = {
            x["id"]: x.get("path", "") for x in discovered if x["id"] in skill_ids
        }
        if len(effective) == len(skill_ids) and all(
            path.startswith(str(skills_root) + "/") for path in effective.values()
        ):
            break
        time.sleep(0.3)
    else:
        raise ValueError("effective skills do not all resolve to the selected source")
    manifest = {
        str(p.relative_to(skills_root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for name in skill_ids
        for p in (skills_root / name).rglob("*.md")
    }
    (root / "manifest.json").write_text(
        json.dumps(
            {
                "opencode": subprocess.check_output(
                    ["opencode", "--version"], text=True
                ).strip(),
                "model": args.model,
                "price": price,
                "skills": effective,
                "sha256": manifest,
            },
            indent=2,
        )
    )
    created = api(
        "/api/session",
        {"location": {"directory": str(root)}, "title": "GigaChat skill evaluation"},
    )
    session_id = created.get("id") or created.get("data", {}).get("id")
    if not session_id:
        raise ValueError("server did not return a session id")
    (root / "session.json").write_text(json.dumps(created, indent=2))
    task = args.task.read_text()
    prompt = (
        "Use the relevant available GigaChat skills and their supporting references. "
        "Work only in this workspace; do not modify skills. Never read secrets or .env files "
        "or print credentials. Do not call model APIs yourself. Write main.py, requirements.txt "
        "and NOTES.md. The evaluation controller will review and execute your program with "
        "runtime credentials supplied separately. Do not substitute mocks for the requested integration.\n\n"
        + task
    )
    env = {
        k: v
        for k, v in os.environ.items()
        if not any(
            word in k.upper()
            for word in (
                "GIGACHAT",
                "API_KEY",
                "ACCESS_TOKEN",
                "SECRET",
                "PASSWORD",
                "CREDENTIAL",
            )
        )
    }
    if password:
        env["OPENCODE_PASSWORD"] = password
    with (
        (root / "trace.jsonl").open("w") as output,
        (root / "stderr.log").open("w") as error,
    ):
        try:
            result = subprocess.run(
                [
                    "opencode",
                    "run",
                    "--server",
                    args.server,
                    "--session",
                    session_id,
                    "--model",
                    args.model,
                    "--auto",
                    "--format",
                    "json",
                    prompt,
                ],
                cwd=root,
                env=env,
                stdout=output,
                stderr=error,
                timeout=args.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            api(f"/api/session/{session_id}/interrupt", {})
            raise
    events = [
        json.loads(line) for line in (root / "trace.jsonl").read_text().splitlines()
    ]
    evidence = check_skill_use(events, skills_root, args.require_skill)
    evidence["agent_exit_code"] = result.returncode
    evidence["generated_main"] = (root / "main.py").is_file()
    (root / "skill-use.json").write_text(json.dumps(evidence, indent=2))
    if result.returncode or not evidence["generated_main"]:
        raise RuntimeError(
            "agent did not complete the program; inspect the saved trace"
        )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
