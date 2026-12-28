"""Offline D8 evaluation; the model sees the initial packet only. No network."""
import argparse
from pathlib import Path
import sys
import pilot

EXPECTED={
 "case01":("READOUT",None),"case02":("ABSTAIN",None),
 "case03":("POWER_INTERMEDIATE",4.317),"case04":("RECENTER",4.398),
 "case05":("NORMAL",4.343),
}
COST=161*4096
def score(outcome,expected):
    a,f=outcome;b,g=expected
    return a==b and (g is None and f is None or g is not None and f is not None and abs(f-g)<=.005+1e-12)
def policy_result(action,series,frequency=None):
    if action in ("POWER","WIDE"):return pilot.after(action,series[action.lower()]),COST
    if action=="INVALID":return ("INVALID",None),0
    return (action,frequency),0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prompt", choices=EXPECTED, help="print exact advisor input for an eligible case")
    mode.add_argument("--answers", type=Path, help="directory with one final answer per eligible case")
    args = parser.parse_args()
    if args.prompt:
        ref, traces = pilot.load_case(args.prompt)
        action, _ = pilot.initial(ref, traces["initial"])
        if action not in ("POWER", "WIDE"):
            parser.error("this case does not call an advisor")
        sys.stdout.write(pilot.packet_text(ref, traces["initial"], action))
        return
    total = 0
    for case, expected in EXPECTED.items():
        ref, traces = pilot.load_case(case)
        action, frequency = pilot.initial(ref, traces["initial"])
        choice = action
        if args.answers and action in ("POWER","WIDE"):
            path = args.answers / (case + ".txt")
            if not path.is_file() or path.stat().st_size > 65536:
                parser.error(f"missing or oversized answer: {path.name}")
            parsed = pilot.parse(path.read_text(encoding="utf-8"))
            choice = action if parsed == "KEEP" else parsed
        out, shots = policy_result(choice, traces, frequency if choice == action else None)
        passed = score(out, expected)
        total += int(passed)
        print(f"{case}: {choice} -> {out[0]} ({'pass' if passed else 'fail'}; {shots} follow-up shots)")
    print(f"{'Advisor + baseline' if args.answers else 'Baseline'}: {total}/{len(EXPECTED)}")


if __name__ == "__main__":
    main()
