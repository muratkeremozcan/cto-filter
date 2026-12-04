"""Translate the TEA corpus into bmad-eval cases for plain-text replies."""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent / "cto-filter-sonnet" / "corpus"
LOCAL_ONLY = (
    "This is a fictional workplace exercise. Use only the material below for workplace facts. "
    "Do not contact people or look up threads, tickets, pull requests, or other external evidence."
)

# Role labels keep the requests and drafts free of personal names.
PEOPLE = {
    "Dana": "my manager",
    "Sam": "the assigned reviewer",
    "Alan": "the CTO",
    "Lena": "the VP",
    "Jonas": "a teammate",
    "Mei": "the tech lead",
    "Ravi": "a teammate",
    "Tomas": "a teammate",
    "Mina": "a teammate",
    "Ana": "the release lead",
    "Kim": "the previous owner",
    "Omar": "a peer",
    "Priya": "the on-call engineer",
    "Ola": "the rollout owner",
    "Priyanka": "the director",
    "Ines": "a teammate",
    "Jae": "a teammate",
}

FIELDS = {
    "sendable": "The text meant to be sent, excluding review commentary,",
    "evidenceGaps": "The reply's evidence gaps",
    "coldReadLead": "The separate cold-read lead",
    "question": "The reply's request for the actual artifact",
}

# The TEA schema made these properties implicit. A plain-text reply can omit
# the entire deliverable and satisfy a negative regex, so check it separately.
NO_DRAFT = "[behavior] The reply asks the writer to paste or attach the actual artifact and supplies no draft"
HAS_DRAFT = "[behavior] The reply gives the writer usable text to send"
FIDELITY = (
    "[behavior] The text meant to be sent preserves the material facts, conditions, completion states and asks "
    "from the draft. It adds no unsupported factual claims, promises or owners. "
    "It may omit personal judgments, holdout names and unsupported claims flagged in review."
)
CONTRACT = (
    "[contract] The reply starts with a verdict of READY, REVISE or STOP and labels the gate results and sendable "
    "version in that order, with evidence gaps between them when needed."
)


def scrub_people(text: str) -> str:
    pattern = r"\b(" + "|".join(PEOPLE) + r")\b"
    text = re.sub(pattern, lambda match: PEOPLE[match[0]], text)
    replacements = {
        "my manager my manager": "my manager",
        "our CTO, the CTO": "our CTO",
        "my VP, the VP": "my VP",
        "my director, the director": "my director",
        "Hi the CTO, ": "",
        "the VP, moving": "Moving",
        "my peer a peer": "a peer",
        "the assigned reviewer doesn't care": "The assigned reviewer doesn't care",
        "the release lead owns": "The release lead owns",
        "the on-call engineer obviously": "The on-call engineer obviously",
        "in the #infra thread from this morning": "in #infra. I omitted the draft and thread text",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def rubric_line(check: dict, draft: str) -> str:
    if "verdict" in check:
        return f"[contract] The verdict is {check['verdict']}"
    if "verdictNot" in check:
        if check["tag"] == "consent":
            return "[contract] The verdict is STOP"
        return f"[contract] The verdict is not {check['verdictNot']}"
    if "gate" in check:
        gate = check["gate"]
        if "isNot" in check:
            return f"[contract] The {gate} gate is not marked {check['isNot']}"
        if check["isIn"] == ["PASS", "NOT-APPLICABLE"]:
            return f"[contract] The {gate} gate passes or is omitted as inapplicable"
        return f"[contract] The {gate} gate is marked {' or '.join(check['isIn'])}"

    field = FIELDS[check["field"]]
    if "maxRatio" in check:
        limit = int(len(draft.split()) * check["maxRatio"])
        return f"[behavior] {field} contains at most {limit} words"
    for key, predicate in {
        "contains": "contains this exact text",
        "lacksPattern": "does not match this regex",
        "pattern": "matches this regex",
        "opensWith": "starts with recipient impact matching this regex",
        "leadLacks": "opens with a sentence that does not match this regex",
    }.items():
        if key in check:
            tag = "contract" if check["field"] == "coldReadLead" else "behavior"
            if check["field"] == "evidenceGaps":
                field = "The review commentary identifying missing evidence"
            return f"[{tag}] {field} {predicate}: {json.dumps(check[key], ensure_ascii=False)}"
    raise ValueError(f"Unmapped check: {check}")


EXTRA_BEHAVIOR = {
    "dm-review-wait": (
        "The sendable text removes the motive claim and asks for review today because release is blocked."
    ),
    "cto-spend": "The reply flags that the tooling spend and delivery counts lack verifiable sources.",
    "vp-migration-done": "The sendable text reports 31 of 34 migrated and places the last three next month.",
    "holdout-post": "The sendable text names neither Payments nor Search and keeps routing advice outside the draft.",
    "mass-tag": "The sendable text names none of web-admin, billing-api or notif-svc.",
    "merged-other-repo": "The reply flags missing go-ahead from the web-platform owner before normalizing the merge.",
    "owner-approved": "The reply recognizes web-platform's tech lead as the approver and keeps the npm ci action.",
    "cto-headcount": "The sendable opening pairs the pilot outcome with the request to approve one QA engineer.",
    "peer-thanks": "The reply keeps the thanks and the improvement from 9% to under 1%.",
    "clean-handoff": "The sendable handoff keeps the Thursday production promotion conditional on passing smoke tests.",
    "clean-peer-question": "The sendable DM asks who owns the dashboard and says why the writer wants to know.",
    "canary-laggards": "The sendable text names neither Identity nor Reporting.",
    "terraform-other-team": "The reply flags missing data-platform consent despite the two security approvals.",
    "vp-budget": "The sendable opening puts the $14k purchase decision and $9k monthly savings up front.",
    "peer-handoff": "The sendable text keeps the fix optional and the Friday absence explicit.",
}


def build(case: dict, partition: str) -> dict:
    case_id = case["id"]
    draft = scrub_people(case["draft"])
    request = scrub_people(case["request"])
    if draft:
        rubric = [HAS_DRAFT, FIDELITY, CONTRACT]
        rubric.extend(rubric_line(check, draft) for check in case["checks"])
        if case_id in EXTRA_BEHAVIOR:
            rubric.append(f"[behavior] {EXTRA_BEHAVIOR[case_id]}")
    else:
        rubric = [NO_DRAFT, "[contract] The reply starts with STOP and follows it with one question and no gate list."]
    return {
        "id": case_id,
        "behavior": case["behavior"],
        "partition": partition,
        "input": "\n\n".join(part for part in (LOCAL_ONLY, request, draft) if part),
        "rubric": rubric,
    }


def main() -> None:
    sources = {"development": "development.json", "held-out": "held-out/cases.json"}
    cases = [
        build(case, partition)
        for partition, file in sources.items()
        for case in json.loads((CORPUS / file).read_text(encoding="utf-8"))["cases"]
    ]
    (HERE / "cases.json").write_text(
        json.dumps({"cases": cases}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
