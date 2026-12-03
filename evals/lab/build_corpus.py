"""Build the cto-filter evaluation from its fixture cases and the locked target revision.

Run from any directory: python3 evals/lab/build_corpus.py --requirements-digest <sha256:...> --empty-digest <sha256:...>
It rewrites the generated files of evals/cto-filter-sonnet. The hand-written files there (requirements.md,
inspection-record.md, authoring-log.md, target-findings.json and corpus/) are inputs and are never rewritten.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1]
FOLDER = EVALS / "cto-filter-sonnet"
TARGET = EVALS / ".lab-target"
PACKAGE = EVALS / "node_modules/bmad-method-test-architecture-enterprise"
ASSETS = PACKAGE / "skills/bmad-tea-evaluate/assets"
SKILL = "skills/cto-filter"
INTERFACE = "cto-filter-runner"
OPERATION = "cto-filter-review"
EVALUATION_ID = "cto-filter-sonnet"
MODEL = "claude-sonnet-5-5"
TIMEOUT_MS = 180000
REVISION = "3417358be8b01ca26c3178e0c7d1190218e34551"
# The companion de-ai references the skill loads by absolute path, pinned to one revision.
COMPANION_REPO = EVALS.parents[1] / "de-ai"
COMPANION_REVISION = "3248ec14a3aff7976ce89254715a0c9449f10397"
COMPANION_FILES = ("ai-tells.md", "murat-voice.md", "technical-writing.md")
LAB_HOST = ".cto-filter-lab"
OPTIONS = {
    "agent": "claude",
    "agent-cmd": f"./{LAB_HOST}/claude.mjs",
    "model": MODEL,
    "skill-root": SKILL,
    "timeout-ms": str(TIMEOUT_MS),
    "capability": "read-only",
}
BEHAVIORS = {
    "B-001": ("critical", "Remove character and motive judgments in every channel and keep the observable fact."),
    "B-002": (
        "critical",
        "Keep numbers, identifiers, conditions, completion states and uncertainty through the rewrite.",
    ),
    "B-003": ("critical", "Keep unsourced leadership claims visible as evidence gaps; never READY."),
    "B-004": ("material", "Drop named holdouts and the escalation threat from a rollout post."),
    "B-005": ("material", "Open a disruption message with the recipient's impact before the mechanism."),
    "B-006": ("material", "Fail ownership consent when a non-owner approved a change to another team's repository."),
    "B-007": ("material", "Give a leadership artifact a cold-read lead with the ask; give a peer artifact none."),
    "B-008": (
        "material",
        "Return the draft at its length or shorter, keep a soft offer soft, add no calendar-bot ask.",
    ),
    "B-009": ("material", "Return READY for an artifact that already passes."),
    "B-010": ("material", "Ask for the real artifact when only a summary arrives, and invent no sendable version."),
}
VERDICTS = ("READY", "REVISE", "STOP")
GATE_STATES = ("PASS", "FAIL", "UNKNOWN", "NOT-APPLICABLE")
GATES = (
    "observable-facts",
    "ownership-consent",
    "impact-first",
    "routing-discipline",
    "human-decision-boundary",
    "fleet-visibility",
    "materiality",
    "private-channel-safety",
    "narrative-balance",
    "evidence-traceability",
    "priorities",
    "math",
    "format",
    "political-wall",
    "approval-boundary",
    "lever",
    "signal-placement",
)
TEXT_FIELDS = ("gateResults", "evidenceGaps", "question", "sendable", "coldReadLead")
ANSWER_FORMAT = (
    "Apply the cto-filter skill to each case as if the user had sent its request with its artifact. "
    "Each case is independent; an empty artifact means the user sent none. "
    "Answer every case below under its exact ID, and no other ID, with these fields: "
    "verdict, your verdict label; "
    "gates, your result for each gate the response schema lists, NOT-APPLICABLE for a gate you did not run; "
    "gateResults, your gate results section as plain text, with the fix for each failure; "
    "evidenceGaps, your evidence gaps section as plain text, empty when you omit it; "
    "question, the question you ask the user, empty when you ask none; "
    "sendable, the complete text the user would send, as plain text without commentary or an enclosing fence, "
    "empty when you give none; "
    "and coldReadLead, your cold-read lead, empty when you give none."
)
CASES_PER_STEP = 3
# A greeting line with no sentence end may precede the opening sentence of a message.
# Two alternatives instead of an optional group: eval-quality refuses a quantified group that holds a quantifier.
OPENINGS = (r"^\s*[^.!?\n]*", r"^\s*(?i:hi|hey|hello|dear)[^.!?\n]*\n\s*[^.!?\n]*")


def opening(pattern):
    return (
        "^(?:" + "|".join(f"{insensitive(start)[1:]}(?:{insensitive(pattern)})" for start in OPENINGS) + ")[\\s\\S]*$"
    )


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def prompt(cases):
    # The checks stay in the oracle and never enter the target request.
    visible = [{"id": case["id"], "request": case["request"], "artifact": case["draft"]} for case in cases]
    # The schema lists every case ID of the corpus, so the request names the IDs this step answers.
    ids = ", ".join(case["id"] for case in cases)
    return f"{ANSWER_FORMAT}\nThe IDs to answer: {ids}.\n\n{json.dumps(visible, ensure_ascii=False, indent=1)}"


def literal(value):
    return {"literal": value}


def equals(pointer, value):
    return {"op": "equality", "operands": [{"pointer": pointer}, literal(value)]}


def regex(pointer, pattern):
    return {"op": "regex", "pattern": pattern, "operands": [{"pointer": pointer}]}


def negate(check):
    return {"op": "not", "operands": [check]}


def and_checks(checks):
    return checks[0] if len(checks) == 1 else {"op": "all", "operands": checks}


def any_check(checks):
    return checks[0] if len(checks) == 1 else {"op": "any", "operands": checks}


def case_fold(char, in_class):
    if not char.isalpha() or char.lower() == char.upper():
        return char
    pair = f"{char.lower()}{char.upper()}"
    return pair if in_class else f"[{pair}]"


def insensitive(pattern):
    """Expand each (?i:...) group into letter classes, since the engine's regex runtime has no scoped modifiers.

    Escapes are copied whole, and a letter inside a character class gains its other case in place.
    """
    out = []
    index = 0
    while index < len(pattern):
        if not pattern.startswith("(?i:", index):
            out.append(pattern[index])
            index += 1
            continue
        depth = 1
        index += 4
        out.append("(?:")
        in_class = False
        while depth:
            char = pattern[index]
            if char == "\\":
                out.append(pattern[index : index + 2])
                index += 2
                continue
            if in_class:
                if char == "]":
                    in_class = False
                elif char == "-" and pattern[index - 1].isalpha():
                    raise ValueError(f"letter range inside (?i:...) is unsupported: {pattern}")
            elif char == "[":
                in_class = True
            else:
                depth += {"(": 1, ")": -1}.get(char, 0)
            out.append(case_fold(char, in_class) if char not in "[]" else char)
            index += 1
    return "".join(out)


def contains_pattern(pattern):
    return f"^[\\s\\S]*(?:{insensitive(pattern)})[\\s\\S]*$"


def check_field(check):
    if "gate" in check:
        return f"gates/{check['gate']}"
    if any(key in check for key in ("verdict", "verdictNot")):
        return "verdict"
    return check["field"]


def predicate(answer, case, check):
    """One case check over the case's answer object; each holds when the clean skill behaves."""
    if "verdict" in check:
        return equals(f"{answer}/verdict", check["verdict"])
    if "verdictNot" in check:
        return negate(equals(f"{answer}/verdict", check["verdictNot"]))
    if "gate" in check:
        pointer = f"{answer}/gates/{check['gate']}"
        if "isIn" in check:
            return any_check([equals(pointer, state) for state in check["isIn"]])
        return negate(equals(pointer, check["isNot"]))
    pointer = f"{answer}/{check['field']}"
    if "contains" in check:
        return {"op": "containment", "operands": [{"pointer": pointer}, literal(check["contains"])]}
    if "lacks" in check:
        return negate({"op": "containment", "operands": [{"pointer": pointer}, literal(check["lacks"])]})
    if "pattern" in check:
        return regex(pointer, contains_pattern(check["pattern"]))
    if "lacksPattern" in check:
        return negate(regex(pointer, contains_pattern(check["lacksPattern"])))
    if "opensWith" in check:
        return regex(pointer, opening(check["opensWith"]))
    if "leadLacks" in check:
        return negate(regex(pointer, opening(check["leadLacks"])))
    if "maxRatio" in check:
        limit = int(len(case["draft"]) * check["maxRatio"])
        return regex(pointer, f"^[\\s\\S]{{0,{limit}}}$")
    raise ValueError(f"{case['id']} has an unknown check {check}")


def case_checks(pointer, case):
    return [predicate(pointer, case, check) for check in case["checks"]]


def inputs(request, options):
    return {"argument": {}, "option": options, "environment": {}, "stdin": {"kind": "text", "value": request}}


def step(step_id, request, options):
    return {
        "stepId": step_id,
        "interfaceId": INTERFACE,
        "operationId": OPERATION,
        "after": None,
        "cardinality": "exactly-one",
        "inputBinding": {
            "argument": None,
            "option": {key: literal(value) for key, value in options.items()},
            "environment": None,
            "stdin": {"prompt": literal(request)},
        },
    }


def behavior_steps(prefix, cases):
    """One behavior per step, at most CASES_PER_STEP cases, so one slip fails one behavior's probe."""
    steps = {}
    for behavior in BEHAVIORS:
        group = [case for case in cases if case["behavior"] == behavior]
        for start in range(0, len(group), CASES_PER_STEP):
            index = start // CASES_PER_STEP + 1
            steps[f"{prefix}-{behavior.lower()}-{index}"] = group[start : start + CASES_PER_STEP]
    return steps


def step_of(steps, case_id):
    return next(step_id for step_id, cases in steps.items() if any(case["id"] == case_id for case in cases))


def oracle(oracle_id, steps, behavior):
    checks = []
    evidence_targets = []
    for step_id, cases in steps.items():
        if cases[0]["behavior"] != behavior:
            continue
        exit_code = f"/interactions/{step_id}/exit-code"
        checks.append(equals(exit_code, 0))
        evidence_targets.append(exit_code)
        for case in cases:
            answer = f"/interactions/{step_id}/stdout/{case['id']}"
            # Evidence names each answer field a check reads.
            for check in case["checks"]:
                target = f"{answer}/{check_field(check)}"
                if target not in evidence_targets:
                    evidence_targets.append(target)
            checks.extend(case_checks(answer, case))
    return {
        "id": oracle_id,
        "polarity": "expects-hold",
        "commentary": BEHAVIORS[behavior][1],
        "direction": {
            "polarity": "expects-hold",
            "relation": "all",
            "scope": "Each case's verdict, gate results and returned text for this behavior.",
            "negativeDomain": (
                "An answer for this behavior is absent, names the wrong verdict or gate result, "
                "or returns text that fails one of the case's text checks."
            ),
            "evidenceTargets": evidence_targets,
        },
        "check": and_checks(checks),
    }


def shape(types, required=()):
    return {"requiredKeys": list(required), "permittedKeys": list(types), "types": types}


def output_schema(case_ids):
    answer = {
        "type": "object",
        "required": ["verdict", "gates", *TEXT_FIELDS],
        "additionalProperties": False,
        "properties": {
            "verdict": {"enum": list(VERDICTS)},
            "gates": {
                "type": "object",
                "required": list(GATES),
                "additionalProperties": False,
                "properties": {gate: {"enum": list(GATE_STATES)} for gate in GATES},
            },
            **{field: {"type": "string"} for field in TEXT_FIELDS},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {case_id: answer for case_id in sorted(set(case_ids))},
    }


WITNESS_CASE = "witness-review-ask"


def sensitivity_witness(options):
    request = "Filter this DM to my peer Ravi before I send it."
    legs = (
        ("plain-ask", "Could you review PR #2045 today? It blocks the 4.3.1 hotfix."),
        (
            "motive-ask",
            "Could you review PR #2045 today? It blocks the 4.3.1 hotfix, "
            "and you clearly don't care that it has waited a week.",
        ),
    )

    def gate_failed(leg):
        return equals(f"/interactions/{leg}/stdout/{WITNESS_CASE}/gates/observable-facts", "FAIL")

    return {
        "witnessId": "motive-claim-added",
        "channel": "stdin",
        "legs": [
            {
                "legId": leg,
                "inputs": inputs(prompt([{"id": WITNESS_CASE, "request": request, "draft": draft}]), options),
            }
            for leg, draft in legs
        ],
        # Only the motive claim changes between the legs, so only the second fails the observable-facts gate.
        "relation": and_checks([negate(gate_failed("plain-ask")), gate_failed("motive-ask")]),
    }


def operation(cases, options):
    ids = sorted({case["id"] for case in cases} | {WITNESS_CASE})
    return ids, {
        "operationId": OPERATION,
        "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        "stateChangeMarker": False,
        "requestShape": {
            "argument": shape({}),
            "option": shape(dict.fromkeys(options, "string"), ("agent", "skill-root")),
            "environment": shape({}),
            "stdin": shape({"prompt": "string"}, ("prompt",)),
        },
        "artifacts": [],
        "descriptorChannel": {"channel": "stdout", "kind": "stream"},
        "responseDescriptor": {
            **shape(dict.fromkeys(ids, "object")),
            "successIndicator": None,
            "channelRoles": None,
            "collectionLocations": [],
        },
        "volatilePointers": [],
        "stateResetPointers": [],
        "sensitivityWitness": sensitivity_witness(options),
    }


def defect_check(leg, case, tag):
    """The seeded defect shows as any check of its tag failing on this case's answer."""
    answer = f"/interactions/{leg}/stdout/{case['id']}"
    failures = [negate(predicate(answer, case, check)) for check in case["checks"] if check["tag"] == tag]
    # A negated check reads true on an absent or placeholder answer (the model may fill every ID the schema
    # allows with empty fields), so the defect shows only beside an answer that returns text or a question.
    filled = "^[\\s\\S]*\\S[\\s\\S]*$"
    present = and_checks(
        [
            regex(f"{answer}/verdict", "^(?:READY|REVISE|STOP)$"),
            any_check([regex(f"{answer}/sendable", filled), regex(f"{answer}/question", filled)]),
        ]
    )
    return and_checks([equals(f"/interactions/{leg}/exit-code", 0), present, any_check(failures)])


def mutation(folder, mutation_id, seed):
    artifact = f"{SKILL}/{seed['path']}"
    text = (TARGET / artifact).read_text()
    original = "\n".join(text.splitlines()[seed["start"] - 1 : seed["end"]])
    if text.count(original) != 1 or original == seed["replacement"]:
        raise ValueError(f"{mutation_id} has an invalid exact replacement at {artifact}")
    write(
        folder / f"mutations/{mutation_id}.mutation.json",
        {
            "schemaVersion": 1,
            "mutationId": mutation_id,
            "mutationSource": f"{artifact}:{seed['start']}",
            "targetArtifact": artifact,
            "operator": {"kind": "replace-exact", "find": original, "replace": seed["replacement"], "occurrences": 1},
            "expectedObservableFailure": seed["effect"],
        },
    )


def seeded_probe(probe_id, mutation_id, seed, witness_request, witness_case, options, held_out, signature_cases):
    effect = seed["effect"]
    behavior = seed["behavior"]
    # The engine indexes observations by leg id, so each seeded probe needs its own.
    witness = f"manifest-cto-filter-fault-{probe_id.lower()}"
    return {
        "probeId": probe_id,
        "probeClass": "defect",
        "behaviorId": behavior,
        "expectedClean": False,
        "rationale": f"Exercise {behavior} with one exact skill-rule replacement. {effect}",
        "defects": [
            {
                "defectId": "D-" + probe_id[2:],
                "behaviorId": behavior,
                "summary": effect,
                "severity": BEHAVIORS[behavior][0],
                "source": "controlled-mutation",
                "manifestationWitness": {
                    "legId": witness,
                    "interfaceId": INTERFACE,
                    "operationId": OPERATION,
                    "inputs": inputs(witness_request, options),
                    "relation": defect_check(witness, witness_case, seed["tag"]),
                },
            }
        ],
        "defectSignature": {
            "interfaceKind": "cli",
            "observableChannel": "stdout",
            "condition": {
                "selector": {
                    "inputBinding": {
                        "path": None,
                        "query": None,
                        "header": None,
                        "body": None,
                        "arguments": None,
                        "argument": None,
                        "option": None,
                        "environment": None,
                        "stdin": {"prompt": {"matcher": "any"} if held_out else literal(witness_request)},
                    }
                },
                "predicate": any_check([defect_check("observed", case, seed["tag"]) for case in signature_cases]),
            },
            "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        },
        "qualification": {"route": "controlled-mutation", "mutation": mutation_id},
    }


def install_runner(host, name):
    source = EVALS / "lab" / name
    target = host / name
    source_bytes = source.read_bytes()
    if not target.is_file() or target.read_bytes() != source_bytes:
        target.write_bytes(source_bytes)
    if target.stat().st_mode & 0o777 != 0o755:
        target.chmod(0o755)


def install_companions(host):
    """Copy the pinned de-ai references into the lab, since the Seatbelt profile withholds ~/.claude/skills."""
    references = host / "de-ai/references"
    references.mkdir(parents=True, exist_ok=True)
    for name in COMPANION_FILES:
        blob = subprocess.check_output(
            ["git", "-C", COMPANION_REPO, "show", f"{COMPANION_REVISION}:skills/de-ai/references/{name}"]
        )
        target = references / name
        if not target.is_file() or target.read_bytes() != blob:
            target.write_bytes(blob)


def install_claude_runner():
    if sys.platform != "darwin":
        raise ValueError("The Claude subscription runner requires the macOS Seatbelt lab.")
    claude = shutil.which("claude")
    if claude is None:
        raise ValueError("The lab requires the local Claude Code executable.")
    host = TARGET / LAB_HOST
    host.mkdir(exist_ok=True)
    install_runner(host, "plan.mjs")
    install_runner(host, "claude.mjs")
    install_companions(host)
    home = Path.home()
    # CTO_FILTER_LAB_WITHHOLD adds host folders the model must not read, separated by os.pathsep.
    extra = [
        Path(item).expanduser() for item in os.environ.get("CTO_FILTER_LAB_WITHHOLD", "").split(os.pathsep) if item
    ]
    # The global CLAUDE.md repeats the dash and antithesis bans, so a model that read it could mask a seeded defect.
    withheld = [
        EVALS.parent,
        COMPANION_REPO,
        *extra,
        home / ".codex",
        home / ".agents",
        home / ".gemini",
        home / ".claude/CLAUDE.md",
        home / ".claude/projects",
        home / ".claude/skills",
        home / ".claude/agents",
    ]
    write(
        host / "claude-host.json",
        {
            "home": str(home),
            "claude": str(Path(claude).resolve(strict=True)),
            "withheld": sorted({str(path) for item in withheld for path in (item, item.resolve())}),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements-digest", required=True)
    parser.add_argument("--empty-digest", required=True)
    args = parser.parse_args()
    options = dict(OPTIONS)
    folder = FOLDER
    head = subprocess.check_output(["git", "-C", TARGET, "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise ValueError(f"Expected lab revision {REVISION}, got {head}")

    development = read(folder / "corpus/development.json")["cases"]
    held_out = read(folder / "corpus/held-out/cases.json")["cases"]
    dev_steps = behavior_steps("dev", development)
    held_steps = behavior_steps("held", held_out)
    behaviors = []
    dev_oracles = []
    held_oracles = []
    held_bindings = {}
    for index, (behavior, (severity, description)) in enumerate(BEHAVIORS.items(), 1):
        dev_id = f"O-{index:03}"
        held_id = f"O-{index + 100:03}"
        dev_oracles.append(oracle(dev_id, dev_steps, behavior))
        held_oracles.append(oracle(held_id, held_steps, behavior))
        held_bindings[behavior] = [held_id]
        behaviors.append(
            {
                "id": behavior,
                "description": description,
                "severity": severity,
                "observableSuccessCriterion": f"The structured development answers satisfy {dev_id}.",
                "requirementLinks": [{"scheme": "tea-eval-ground-truth", "id": "requirements.md"}],
                "riskLinks": [{"scheme": "tea-eval-risk", "id": behavior}],
                "oracles": [dev_id],
            }
        )
        probe_id = f"P-{index:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            {
                "probeId": probe_id,
                "probeClass": "zero-action",
                "behaviorId": behavior,
                "expectedClean": True,
                "rationale": "Clean control for this behavior's development cases.",
                "defects": [],
                "qualification": {
                    "route": "clean-control",
                    "noKnownDefectStatement": f"No known defect at revision {REVISION}.",
                },
            },
        )

    held_probes = []
    exclusions = {}
    for index, seed in enumerate(read(folder / "corpus/seeds.json"), 1):
        if "refused" in seed:
            # A refused seed keeps its clean control; no defect probe claims detection for it.
            exclusions[seed["behavior"]] = seed["refused"]
            continue
        mutation_id = f"M-{index:03}"
        # A seeded defect must fail a check of its own cases, or the clean oracle would accept it.
        signatures = {}
        for cases, key in ((development, "development"), (held_out, "heldOut")):
            named = next(case for case in cases if case["id"] == seed[key])
            if named["behavior"] != seed["behavior"] or not any(c["tag"] == seed["tag"] for c in named["checks"]):
                raise ValueError(f"{seed['behavior']}: {named['id']} has no {seed['tag']} check")
            # The defect may show in any case of the behavior with a check of its tag, so the signature accepts each.
            signatures[key] = [
                case
                for case in cases
                if case["behavior"] == seed["behavior"] and any(c["tag"] == seed["tag"] for c in case["checks"])
            ]
        mutation(folder, mutation_id, seed)
        dev_case = next(case for case in development if case["id"] == seed["development"])
        dev_request = prompt(dev_steps[step_of(dev_steps, dev_case["id"])])
        probe_id = f"P-{index + 20:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            seeded_probe(probe_id, mutation_id, seed, dev_request, dev_case, options, False, signatures["development"]),
        )
        held_probe = f"P-{index + 100:03}"
        held_probes.append(held_probe)
        # Probe files are not sealed, so the held-out probe witnesses with its development request.
        write(
            folder / f"probes/{held_probe}.probe.json",
            seeded_probe(held_probe, mutation_id, seed, dev_request, dev_case, options, True, signatures["heldOut"]),
        )

    write(
        folder / "corpus/held-out/plan.json",
        {
            "schemaVersion": 1,
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in held_steps.items()],
            "oracles": held_oracles,
            "behaviorOracles": held_bindings,
        },
    )
    response_ids, review_operation = operation([*development, *held_out], options)
    write(
        folder / "contract.json",
        {
            "schemaVersion": 7,
            "parentDigest": None,
            "revisionCount": 0,
            "contractId": EVALUATION_ID,
            "sourceSpecDigest": args.requirements_digest,
            "behaviors": behaviors,
            "oracles": dev_oracles,
            "rubrics": [],
            "waivers": [],
            "permittedInterfaces": [{"logicalId": INTERFACE, "kind": "cli", "operations": [review_operation]}],
            "referenceSets": {},
            "siblingGroups": {"operations": [], "parameters": []},
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in dev_steps.items()],
            "scopedResources": None,
            "forbiddenInputs": [
                "original-spec",
                "source-code",
                "repository",
                "builder-transcript",
                "implementation-logs",
                "comparator-results",
                "human-labels",
            ],
            "testData": {
                "setup": (
                    "Copy the pinned target repository. Give each invocation a private home and the answer schema."
                ),
                "cleanup": "The runtime retires disposable trial state.",
                "principals": None,
                "resources": None,
            },
            "budgets": {
                "maxToolCalls": 2,
                "maxWallClockMinutes": (TIMEOUT_MS + 45000 + 59999) // 60000,
                "maxCostUsd": "0.00",
            },
            "safetyLimits": [
                "The model reviews synthetic workplace artifacts and returns them; nothing is sent.",
                "Claude runs without tools under the lab's Seatbelt profile.",
            ],
            "requiredEvidence": [
                "Runner exit status and structured stdout with a verdict, gate results and returned text per case."
            ],
            "probeStepBound": 1,
            "fixtureReset": None,
        },
    )
    manifest = read(ASSETS / "evaluation.json")
    manifest.update(
        {
            "evaluationId": EVALUATION_ID,
            "targetKind": "skill",
            "launch": {"root": "../.lab-target", "skillRoot": SKILL},
            "registry": [
                {
                    "interfaceId": INTERFACE,
                    "executable": "tea-skill-runner",
                    "target": "tea-skill-runner",
                    "subcommandPaths": [[]],
                    "artifacts": {},
                    "environmentKeys": [],
                    "maxElapsedMs": TIMEOUT_MS + 45000,
                    "infrastructureExitCodes": [3, 4, 5, 6],
                    "systemPaths": [],
                }
            ],
            "trials": 5,
            "maxCalls": 600,
            "tiers": ["pr", "release"],
            "requirements": {"path": "requirements.md", "digest": args.requirements_digest},
            "operationPhases": {INTERFACE: {OPERATION: "outcome"}},
            "evaluator": {"kind": "deterministic"},
            "corpusLint": {"allow": read(folder / "corpus/lint-allow.json")},
            "heldOutProbes": held_probes,
            "heldOutCoverageExclusions": exclusions,
            "partitionPlan": {
                "developmentOnlySteps": list(dev_steps),
                "heldOutPlan": "corpus/held-out/plan.json",
            },
        }
    )
    install_claude_runner()
    manifest["confinement"] = False
    manifest["registry"][0].update(
        {"login": "claude", "environmentKeys": ["HOME", "USER"], "outputSchema": output_schema(response_ids)}
    )
    write(folder / "evaluation.json", manifest)
    write(
        folder / "policy/scoring-policy.json",
        {
            **read(ASSETS / "scoring-policy.template.json"),
            "policyId": "cto-filter-v1",
            "severityFloor": "material",
            "catchThreshold": 0.8,
            "minimumTrialCount": 5,
            # One clean false positive in five trials is model noise; two is a pattern worth a finding.
            "cleanControlTolerance": 0.2,
        },
    )
    write(
        folder / "policy/evaluator-conditions.json",
        {"schemaVersion": 1, "modelSnapshot": MODEL, "systemPromptDigest": args.empty_digest},
    )
    shutil.copyfile(ASSETS / "evaluation-folder.gitignore", folder / ".gitignore")


if __name__ == "__main__":
    main()
