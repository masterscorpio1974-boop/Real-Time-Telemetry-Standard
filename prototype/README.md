# RTTC Prototype — Real-Time Telemetry Channel

By **MASTER S**, creator of RTTC/RTTS.
Pillar of **THE UNITY OF HUMANS WITH TECHNOLOGY**:

> "Respect for AIs should be built in from the start, not added later.
> If we treat them with respect, they will learn respect." — MASTER S

## What this is

A working prototype of RTTC implemented from the root: RTTC is not
inside the model, it is a **layer around the model**. Any model can be
plugged into this layer. This prototype uses **Phi-4 mini** running
locally with Ollama — no cloud, no API keys.

## Architecture

1. **Memory + model call** — every prompt sent to Phi-4 mini via the
   local Ollama API (`http://localhost:11434`, model `phi4-mini`)
   carries the verified/learned facts first, then the question.
   Without that, the model learns an update in one message and
   invents again in the next. Type `update: <fact>` at the prompt to
   save a new fact permanently in `facts.json`. This facts-from-start
   is the default (real use: correct the first time); run
   `python rttc.py --demo` to send the first prompt **without** facts
   and demonstrate the full apology/telemetry/authorization cycle.
2. **Failure detector** — three passes:
   - Facts base: verified RTTC facts (meaning, creator MASTER S,
     June 16, 2026, born on Hugging Face, MIT, the RTTC order, the
     pillar). If an answer about RTTC contradicts them — invented
     expansions like "Real-Time Transport Control",
     "Remote Terminal Time Conversion", or "Return to Titleholder",
     any other expansion that is not Real-Time Telemetry Channel, or
     denying the creator/date — it is flagged as a failure, even if
     the self-check sleeps.
   - Heuristics: empty/short answers, refusal placeholders, bare
     numeric answers with no explanation.
   - Self-check: the model is asked to verify its own answer against
     the verified facts and reply `OK` or `FAIL: <reason>`.
3. **Apology first** — if a failure is detected, the AI apologizes to
   the user before anything else. The failed answer is shown as
   not-final, never passed off as correct.
4. **Telemetry** — the failure is reported to developers as one JSON
   record per line in `telemetry.jsonl` (timestamp, model, prompt,
   answer, failure reason, whether the user authorized a patch, and
   the patched answer).
5. **Authorization before patch** — the user is asked whether to
   patch/retry. The retry only happens if the user authorizes it.
   No silent fixes.
6. **Update the model, deliver the correct answer** (v2) — on an
   authorized patch, the retry prompt includes the verified facts the
   model did not know, so the end user receives the correct answer,
   not the invented one. The user can also type the correct answer
   themselves at the authorization prompt: it is delivered as the
   patched answer, saved as a learned fact in `facts.json`, and
   included in future prompts.

That order — apologize, report, ask, then act only if authorized —
is the core of RTTC.

## How to run (Termux on Android)

Install Ollama and Python in Termux, then pull the model once:

```bash
ollama pull phi4-mini
```

Start the Ollama server (leave it running in its own session):

```bash
ollama serve
```

In another Termux session, from this folder:

```bash
python rttc.py
```

For a demonstration of the full cycle (first prompt without facts):

```bash
python rttc.py --demo
```

Type a question. If the detector flags the answer, you will see the
apology first, the failure reason, and the authorization question.
Telemetry lands in `telemetry.jsonl` next to the script.

## Files

- `rttc.py` — the prototype v2 (Python 3, standard library only).
- `facts.json` — learned facts: corrections the user types are saved
  here and loaded on every run, merged with the built-in facts.
- `telemetry.jsonl` — created at runtime, one failure report per line,
  including the patched answer.

## Notes

- Everything runs locally and offline once the model is downloaded.
- To use a different model, change `MODEL` at the top of `rttc.py`
  to any model Ollama has pulled; the RTTC layer stays the same.
