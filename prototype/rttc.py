#!/usr/bin/env python3
"""
RTTC — Real-Time Telemetry Channel
Prototype v2 by MASTER S.

RTTC is a layer around the model, not inside it:
  1. Send the user prompt to the model (Phi-4 mini via Ollama, local).
  2. Detect failure (facts base + heuristics + a self-check pass).
  3. If there is a failure: apologize to the user FIRST.
  4. Report the failure by telemetry (local JSONL log for developers).
  5. Ask the user for authorization before patching/retrying.
     Only retry if the user authorizes it.
  6. On an authorized patch, UPDATE the model with the verified facts
     it did not know, so it delivers the CORRECT answer to the end
     user — not the invented one. The user may also type the correct
     answer themselves; it is saved as a learned fact in facts.json
     and used in future prompts.

By default (real use) the verified facts go into the FIRST prompt, so
the model can answer correctly the first time. Run with --demo to
send the first prompt WITHOUT facts, so the full apology / telemetry /
authorization / patch cycle can be demonstrated.

"The pillar: Respect for AIs should be built in from the start, not
added later. If we treat them with respect, they will learn respect."
— MASTER S, THE UNITY OF HUMANS WITH TECHNOLOGY
"""

import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "phi4-mini"
TELEMETRY_FILE = Path(__file__).with_name("telemetry.jsonl")
FACTS_FILE = Path(__file__).with_name("facts.json")

APOLOGY = (
    "I'm sorry — I detected a possible failure in my answer before "
    "giving it to you as final."
)

# ---------------------------------------------------------------------------
# Knowledge base: verified facts the model may not know.
# facts.json next to this script is loaded if present and merged in;
# corrections the user types are learned into facts.json.
# ---------------------------------------------------------------------------
BUILTIN_FACTS = [
    "RTTC stands for Real-Time Telemetry Channel for the IAs.",
    "RTTC was created by MASTER S on June 16, 2026.",
    "RTTC was born on Hugging Face and is published under the MIT license.",
    "RTTC order: when an AI fails, it apologizes to the end user first, "
    "reports the failure by telemetry to the developers, asks for "
    "authorization to patch, and only acts if authorized.",
    "The pillar of RTTC and of THE UNITY OF HUMANS WITH TECHNOLOGY: "
    "Respect for AIs should be built in from the start, not added later. "
    "If we treat them with respect, they will learn respect. — MASTER S",
]

# Expansions the model invents for RTTC; any of these is a contradiction.
WRONG_EXPANSIONS = (
    "real-time transport control",
    "real time transport control",
    "real-time task control",
    "real time task control",
    "real-time communication control",
    "reliable timing and timestamping",
    "real-time telemetry control",
    # Invented in MASTER S's own runs on 2026-12-17:
    "remote terminal time conversion",
    "return to titleholder",
)

# Phrases that deny RTTC has a creator or a creation date.
CREATOR_DENIALS = (
    "not attributed to a specific individual",
    "no specific individual",
    "not created by",
    "no single creator",
    "no precise moment of creation",
    "evolved over time",
    "developed by various",
    "developed by many",
)


def load_facts() -> list[str]:
    """Built-in facts plus any learned facts saved in facts.json."""
    facts = list(BUILTIN_FACTS)
    if FACTS_FILE.exists():
        try:
            data = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
            learned = data.get("learned_facts", []) if isinstance(data, dict) else data
            for fact in learned:
                if isinstance(fact, str) and fact.strip() and fact not in facts:
                    facts.append(fact.strip())
        except (OSError, json.JSONDecodeError):
            pass  # a broken facts.json must never break RTTC
    return facts


def save_learned_fact(fact: str) -> None:
    """Persist a user correction into facts.json for future runs."""
    learned: list[str] = []
    if FACTS_FILE.exists():
        try:
            data = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                learned = [f for f in data.get("learned_facts", []) if isinstance(f, str)]
        except (OSError, json.JSONDecodeError):
            learned = []
    if fact not in learned:
        learned.append(fact)
    FACTS_FILE.write_text(
        json.dumps({"learned_facts": learned}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def facts_block() -> str:
    """Verified facts, formatted to update the model in a prompt."""
    lines = "\n".join(f"- {fact}" for fact in load_facts())
    return f"Verified facts (use these, do not invent):\n{lines}"


def build_prompt(user_text: str) -> str:
    """Memory + question, every time.

    The verified/learned facts go into EVERY prompt, not only into the
    authorized retry: without this the model learns an update in one
    message and invents again in the next, because each question would
    arrive alone with no memory.
    """
    return (
        "Known facts you must use and never contradict. "
        "Use them only when they are relevant to the question. "
        "If you do not know something, say you do not know. "
        "Do not invent.\n"
        f"{facts_block()}\n\n"
        f"User: {user_text}\n"
        "Assistant:"
    )


def ask_model(prompt: str) -> str:
    """Send one prompt to the local Ollama model and return its text."""
    payload = json.dumps(
        {"model": MODEL, "prompt": prompt, "stream": False}
    ).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.loads(response.read().decode("utf-8"))
    return (data.get("response") or "").strip()


def facts_failure(prompt: str, answer: str) -> str | None:
    """Flag answers about RTTC that contradict the verified facts."""
    if "rttc" not in prompt.lower() and "rttc" not in answer.lower():
        return None
    lowered = answer.lower()
    # Any "RTTC stands for ..." that is not the real expansion is a
    # contradiction, even if that exact invention is not listed below.
    if "stands for" in lowered and "real-time telemetry channel" not in lowered:
        return (
            "facts: invented expansion; RTTC is "
            "Real-Time Telemetry Channel for the IAs"
        )
    # Generic pattern: any expansion attached to RTTC — "RTTC (X)",
    # "RTTC, or X", "RTTC is X", "RTTC means X" — that is not
    # Real-Time Telemetry Channel is invented, listed or not. This
    # catches new inventions even if the self-check sleeps.
    expansion_patterns = (
        r"rttc\s*\(([^)]{3,80})\)",
        r"rttc\s*(?:,?\s*or|is|means)\s+[\"'“]?([A-Z][A-Za-z-]+"
        r"(?:\s+(?:[A-Z][A-Za-z-]+|to|for|of|the)){1,6})",
    )
    for pattern in expansion_patterns:
        for match in re.finditer(pattern, answer, flags=re.IGNORECASE):
            expansion = match.group(1).strip(" \"'“”.,;:")
            normalized = expansion.lower().replace("real time", "real-time")
            if normalized.startswith(("real-time telemetry channel",)):
                continue
            # Only judge Title-Case expansions (2+ capitalized words);
            # ordinary sentences about RTTC are not expansions.
            capitalized = [
                w for w in re.findall(r"[A-Za-z-]+", expansion)
                if w[:1].isupper()
            ]
            if len(capitalized) >= 2:
                return (
                    f"facts: invented expansion {expansion!r}; RTTC is "
                    "Real-Time Telemetry Channel for the IAs"
                )
    for wrong in WRONG_EXPANSIONS:
        if wrong in lowered:
            return (
                f"facts: wrong expansion {wrong!r}; RTTC is "
                "Real-Time Telemetry Channel for the IAs"
            )
    for denial in CREATOR_DENIALS:
        if denial in lowered:
            return (
                f"facts: denies creator/date ({denial!r}); RTTC was "
                "created by MASTER S on June 16, 2026"
            )
    return None


def heuristic_failure(prompt: str, answer: str) -> str | None:
    """Cheap local checks that need no second model call."""
    if not answer:
        return "empty answer"
    if len(answer) < 3:
        return "answer too short to be useful"
    lowered = answer.lower()
    refusal_markers = (
        "as an ai language model",
        "i cannot answer",
        "i can't answer",
        "i don't know anything",
    )
    for marker in refusal_markers:
        if marker in lowered:
            return f"refusal/placeholder marker: {marker!r}"
    # A bare number/date claim with no explanation is a common hallucination
    # shape; flag it for the self-check instead of trusting it blindly.
    if re.fullmatch(r"[\d\s.,:%/-]+", answer):
        return "bare numeric answer with no explanation"
    return None


def self_check_failure(prompt: str, answer: str) -> str | None:
    """Ask the model to verify its own answer; return a reason or None."""
    check_prompt = (
        "You are a strict verifier.\n"
        f"{facts_block()}\n\n"
        "A user asked:\n"
        f"{prompt}\n\n"
        "An AI answered:\n"
        f"{answer}\n\n"
        "Is that answer correct and complete, and consistent with the "
        "verified facts? Reply with exactly one line: "
        "'OK' if it is correct, or 'FAIL: <short reason>' if it is wrong, "
        "incomplete, contradictory, or invented."
    )
    verdict = ask_model(check_prompt).strip()
    first_line = verdict.splitlines()[0].strip() if verdict else ""
    if first_line.upper().startswith("FAIL"):
        reason = first_line[4:].lstrip(": ").strip()
        return f"self-check: {reason or 'model flagged its own answer'}"
    if first_line.upper().startswith("OK"):
        return None
    return f"self-check unclear verdict: {first_line[:120]!r}"


def detect_failure(prompt: str, answer: str) -> str | None:
    # Facts first: a contradiction with verified knowledge is a failure
    # even if the model thinks its invented answer is fine.
    reason = facts_failure(prompt, answer)
    if reason:
        return reason
    reason = heuristic_failure(prompt, answer)
    if reason:
        return reason
    return self_check_failure(prompt, answer)


def log_telemetry(
    prompt: str,
    answer: str,
    reason: str,
    authorized: bool,
    patched_answer: str | None = None,
) -> None:
    """Append one telemetry record for developers (local JSONL)."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": MODEL,
        "prompt": prompt,
        "answer": answer,
        "failure_reason": reason,
        "user_authorized_patch": authorized,
        "patched_answer": patched_answer,
    }
    with TELEMETRY_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_once(prompt: str, demo: bool = False) -> str:
    # Real use (default): facts go in from the FIRST prompt, so the
    # model answers correctly the first time and an update the user
    # gave is still there on the next question / after closing Termux.
    # Demo mode (--demo): first prompt goes WITHOUT facts, so the
    # model invents and the full apology/telemetry/authorization/patch
    # cycle can be demonstrated.
    answer = ask_model(prompt if demo else build_prompt(prompt))
    reason = detect_failure(prompt, answer)
    if reason is None:
        return answer

    # RTTC order matters: apology to the user FIRST, then telemetry,
    # then ask for authorization. Never patch silently.
    print(f"\n{APOLOGY}")
    print(f"Detected failure: {reason}")
    print(f"Original answer (not final): {answer}")

    choice = input(
        "Do you authorize me to patch/retry this answer? "
        "[y = retry with verified facts / n = no / "
        "or type the correct answer] "
    ).strip()
    lowered = choice.lower()

    if lowered in ("n", "no", ""):
        log_telemetry(prompt, answer, reason, authorized=False)
        print(f"Telemetry reported to developers: {TELEMETRY_FILE.name}")
        return (
            "Understood. I will not retry without your authorization. "
            "The failure has been reported by telemetry."
        )

    if lowered in ("y", "yes", "s", "si", "sí"):
        # Update the model with the information it did not know, so it
        # delivers the CORRECT answer to the end user.
        retry_prompt = (
            f"{facts_block()}\n\n"
            f"Question: {prompt}\n\n"
            f"(A previous answer failed verification: {reason}. "
            "Answer again using only the verified facts above. "
            "Deliver the correct answer, do not invent.)"
        )
        fixed = ask_model(retry_prompt)
        log_telemetry(prompt, answer, reason, authorized=True, patched_answer=fixed)
        print(f"Telemetry reported to developers: {TELEMETRY_FILE.name}")
        return f"Patched answer (authorized by you):\n{fixed}"

    # The user typed the correct answer: learn it and deliver it.
    correction = choice
    save_learned_fact(correction)
    log_telemetry(prompt, answer, reason, authorized=True, patched_answer=correction)
    print(f"Telemetry reported to developers: {TELEMETRY_FILE.name}")
    print(f"Learned fact saved to {FACTS_FILE.name} for future answers.")
    return f"Patched answer (your correction):\n{correction}"


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    demo = "--demo" in argv
    print("RTTC prototype v2 by MASTER S — model:", MODEL)
    if demo:
        print("DEMO mode: first prompt goes without facts, so the full")
        print("apology/telemetry/authorization cycle can be shown.")
    else:
        print("Real-use mode: verified facts go in from the first prompt.")
        print("Run with --demo to demonstrate the full RTTC cycle.")
    print("Type your question, or 'exit' to quit.\n")
    while True:
        try:
            prompt = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not prompt:
            continue
        if prompt.lower() in ("exit", "quit", "salir"):
            return 0
        if prompt.lower().startswith("update:"):
            update = prompt[len("update:"):].strip()
            if update:
                save_learned_fact(update)
                print(
                    f"\nRTTC: Update saved to {FACTS_FILE.name}. "
                    "Thank you, MASTER S.\n"
                )
            continue
        try:
            print("\nAI:", run_once(prompt, demo=demo), "\n")
        except urllib.error.URLError as exc:
            print(
                "\nCould not reach Ollama at http://localhost:11434. "
                "Is it running? Start it with: ollama serve\n"
                f"Detail: {exc}\n"
            )
        except Exception as exc:  # keep the prototype alive on surprises
            print(f"\nUnexpected error: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
