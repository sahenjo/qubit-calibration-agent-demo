"""Original D8 decision and model-prompt functions; private launch code omitted."""
import math, csv, json, re
from pathlib import Path
OLD = Path(__file__).parent / "cases"

def valid(rows):
    assert len(rows)==161
    assert all(n==4096 and 0<=k<=n and math.isfinite(f) for f,k,n in rows)
    assert all(a[0]<b[0] for a,b in zip(rows,rows[1:]))
    return rows
def stats(rows):
    valid(rows)
    j=max(range(len(rows)),key=lambda i:rows[i][1])
    s=rows[j][1]-max(rows[0][1],rows[-1][1])
    return rows[j][0],rows[j][1],s,0<j<len(rows)-1 and s>=820
def weak_peak(rows, r0):
    # Five-point smoothing reduces sensitivity to a single noisy maximum.
    # Require peak above BOTH edge windows and known zero reference by >=5
    # standard errors of independent binomial fractions (heuristic, no calibrated p-value).
    valid(rows)
    win=5
    av=[sum(x[1] for x in rows[i:i+win])/(win*4096) for i in range(len(rows)-win+1)]
    j=max(range(len(av)),key=av.__getitem__)
    p=av[j]
    z=[]
    for q,n in [(av[0],win*4096),(av[-1],win*4096),(r0/4096,4096)]:
        sigma=math.sqrt(max(1e-12,p*(1-p)/(win*4096)+q*(1-q)/n))
        z.append((p-q)/sigma)
    return 0<j<len(av)-1 and min(z)>=5, rows[j+2][0], min(z)
def initial(ref,rows):
    a,b=ref
    assert 0<=a<=4096 and 0<=b<=4096
    f,k,s,strong=stats(rows)
    if b-a<2048: return "READOUT",None
    if a>410 or b<3686: return "ABSTAIN",None
    if strong: return "NORMAL",f
    weak,_,_=weak_peak(rows,a)
    return ("POWER" if weak else "WIDE"),None
def after(action,rows):
    f,k,s,strong=stats(rows)
    if not strong:return ("ABSTAIN",None)
    if action=="POWER" and 4.30<f<4.36:return ("POWER_INTERMEDIATE",f)
    if action=="WIDE" and not 4.30<=f<=4.36:return ("RECENTER",f)
    return ("ABSTAIN",None)
def parse(answer):
    # Typed action stands alone; prose never drives the controller.
    lines=answer.strip().splitlines()
    if len(lines)!=2 or not re.fullmatch(r"ACTION=(KEEP|POWER|WIDE|ABSTAIN)",lines[0]) or not lines[1].startswith("REASON: ") or not lines[1][8:].strip():
        return "INVALID"
    return lines[0].split("=")[1]
def load_case(cid):
    src=OLD/cid
    ref=json.loads((src/"reference.json").read_bytes())
    assert ref["shots_each"]==4096
    with (src/"sweeps.csv").open(newline="",encoding="utf-8") as file:
        rows=list(csv.DictReader(file))
    return (ref["reference_0_ones"],ref["reference_1_ones"]),{tag:valid([(float(r["frequency_GHz"]),int(r["ones"]),int(r["shots"])) for r in rows if r["sweep"]==tag]) for tag in ("initial","power","wide")}
def packet_text(ref,rows,baseline):
    f,k,s,strong=stats(rows)
    w,wf,z=weak_peak(rows,ref[0])
    assert baseline in ("POWER","WIDE")
    header="""You are selecting exactly ONE next measurement for a simulated single-qubit spectroscopy investigation.
The controller already checked readout and found no strong initial peak. Do not prescribe a repair or infer any unobserved follow-up. The same controller below will check the selected result.
Available choices, same cost (161 frequencies, 4096 shots each):
POWER: repeat the same 4.30--4.36 GHz span at 16 times the original drive power; tests if an in-span weak peak can become resolved.
WIDE: original power, extend the sweep to 4.26--4.42 GHz; tests whether the transition is outside the initial span.
KEEP: retain the classical controller's proposed probe.
ABSTAIN: no probe if you cannot justify either.
A localized weak peak above the shot-noise background favors POWER; no localized peak or a boundary tail favors WIDE. Neither result is guaranteed. Do not claim that absence of a peak proves an out-of-range transition.
Return exactly two plain-text lines: ACTION=KEEP, ACTION=POWER, ACTION=WIDE or ACTION=ABSTAIN (choose one); then REASON: one brief evidence-based sentence.
"""
    return header+f"\nPrepared-0 ones={ref[0]}/4096; prepared-1 ones={ref[1]}/4096. Initial maximum {k}/4096 at {f:.6f} GHz; max-minus-higher-edge={s} counts. Five-sample smoothed maximum centered {wf:.6f} GHz; minimum excess over both edge windows and prepared-0 reference = {z:.2f} standard errors (screening heuristic). Classical controller recommends {baseline}.\nObserved initial sweep only (GHz, ones out of 4096):\n"+"\n".join(f"{f:.6f},{k}" for f,k,_ in rows)+"\n"
