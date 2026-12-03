"""Call the lab runner on development cases outside tea-evaluate and report each case check.

Run: python3 evals/lab/direct_check.py --case <id> [--case <id> ...] [--mutation M-001] [--repeat 2]
It reads development cases only; held-out cases stay closed to the gap loop.
Each call is one target invocation on the same model and adapter tea-evaluate uses, so count it in the budget.
A result here is a diagnosis, never a score: eval-quality alone decides verdicts.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_corpus as lab  # noqa: E402


def passes(case, check, answer):
    if "verdict" in check:
        return answer["verdict"] == check["verdict"]
    if "verdictNot" in check:
        return answer["verdict"] != check["verdictNot"]
    if "gate" in check:
        state = answer["gates"][check["gate"]]
        return state in check["isIn"] if "isIn" in check else state != check["isNot"]
    text = answer[check["field"]]
    if "contains" in check:
        return check["contains"] in text
    if "lacks" in check:
        return check["lacks"] not in text
    if "pattern" in check:
        return re.search(check["pattern"], text) is not None
    if "lacksPattern" in check:
        return re.search(check["lacksPattern"], text) is None
    if "opensWith" in check:
        return any(re.match(start + f"(?:{check['opensWith']})", text) for start in lab.OPENINGS)
    if "leadLacks" in check:
        return not any(re.match(start + f"(?:{check['leadLacks']})", text) for start in lab.OPENINGS)
    if "maxRatio" in check:
        return len(text) <= int(len(case["draft"]) * check["maxRatio"])
    raise ValueError(check)


def workspace(mutation_id):
    """A disposable copy of the lab target, with one mutation applied when named."""
    root = Path(tempfile.mkdtemp(prefix="cto-filter-direct-"))
    shutil.copytree(lab.TARGET, root / "target", ignore=shutil.ignore_patterns(".git"))
    if mutation_id:
        spec = json.loads((lab.FOLDER / f"mutations/{mutation_id}.mutation.json").read_text())
        path = root / "target" / spec["targetArtifact"]
        text = path.read_text()
        if text.count(spec["operator"]["find"]) != 1:
            raise ValueError(f"{mutation_id} does not apply exactly once")
        path.write_text(text.replace(spec["operator"]["find"], spec["operator"]["replace"]))
    return root


def call(target, cases):
    ids = sorted({case["id"] for case in cases})
    schema = json.dumps(lab.output_schema(ids))
    request = f"Skill runner preamble.\n----- request -----\n{lab.prompt(cases)}"
    result = subprocess.run(
        ["node", f"{lab.LAB_HOST}/claude.mjs", "--json-schema", schema],
        cwd=target,
        input=request,
        capture_output=True,
        text=True,
        timeout=lab.TIMEOUT_MS / 1000 + 30,
    )
    if result.returncode != 0:
        return None, result.stderr.strip()[-400:]
    reply = json.loads(result.stdout)
    return reply.get("structured_output"), f"${reply.get('total_cost_usd', 0):.3f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", required=True)
    parser.add_argument("--mutation")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--show", action="store_true", help="print each answer")
    args = parser.parse_args()
    development = {case["id"]: case for case in lab.read(lab.FOLDER / "corpus/development.json")["cases"]}
    cases = [development[case_id] for case_id in args.case]
    root = workspace(args.mutation)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            replies = list(pool.map(lambda _: call(root / "target", cases), range(args.repeat)))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    label = args.mutation or "clean"
    for attempt, (answers, note) in enumerate(replies, 1):
        print(f"== {label} attempt {attempt} {note}")
        if answers is None:
            continue
        for case in cases:
            answer = answers.get(case["id"])
            if answer is None:
                print(f"  {case['id']}: no answer")
                continue
            failed = [check for check in case["checks"] if not passes(case, check, answer)]
            status = "pass" if not failed else "FAIL " + "; ".join(json.dumps(check) for check in failed)
            print(f"  {case['id']} [{answer['verdict']}]: {status}")
            if args.show or failed:
                print("    " + json.dumps(answer, ensure_ascii=False))


if __name__ == "__main__":
    main()
