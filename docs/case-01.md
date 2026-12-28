# Case 01: Which way should the drive frequency move?

**Paper example, not a result.** Every count below was chosen by hand to check the arithmetic and decision path. The fault is hidden from the solver. Both a competent physics comparator and an agent should solve this positive control; it is not a test of agent advantage.

## What the solver knows

One qubit; detuning δ = qubit frequency minus drive frequency, with |δ| ≤ 1.5 MHz. A positive δ calls for **raising the drive frequency**. We assume ideal, instantaneous, calibrated π/2 pulses, known contrast 0.90, balanced readout and no independent phase offset. These assumptions are part of the task, not conclusions from the counts.

Apply +X90, wait 125 ns (0.125 µs), then apply either +X90 (setting X) or −Y90 (setting Q). Our phase convention during the wait is |1⟩ → exp(−i 2πδτ)|1⟩. For θ = 2πδτ, the probability of measuring a one is:

- X: (1 + 0.90 cos θ)/2.
- Q: (1 + 0.90 sin θ)/2.

Use MHz with µs. Swapping the phase convention or the direction of the Q pulse can reverse the sign. Do not copy the sign to a hardware setup without checking it there.

## Make the decision

1. **Start:** X gives 105 ones in 128 shots. At +1 MHz and −1 MHz, X has the same expected value. This alone does not determine the direction to turn the drive.
2. **Choose:** spend at most 128 more shots repeating X or measuring Q, or abstain. Q distinguishes the two signs under these assumptions. The solver sees the Q count only after choosing Q.
3. **Observe:** Q gives 104 ones in 128. Its response is above one half, consistent with positive detuning on the specified interval.
4. **Estimate:** the centered Q and X responses are 2×104/128−1 = 0.625 and 2×105/128−1 = 0.640625. Their common contrast cancels in the angle: atan2(0.625, 0.640625)/(2π × 0.125 µs) ≈ +0.984 MHz. The suggested adjustment on a 0.1 MHz grid is **+1.0 MHz to the drive**, not to the qubit. Grid spacing is not accuracy: a rough one-standard-deviation sampling uncertainty is about 0.10 MHz under the stated assumptions.

Both arms start with the same observations, menu and budget. A single wait cannot distinguish this detuning from an independent phase offset; drift between settings can also mislead us.

## Illustration of a fresh check

For a future experiment, lock the proposal before drawing new shots. H is the healthy reference; F keeps the fault and does not apply the adjustment; A keeps the fault and applies the adjustment. The following **invented counts are illustrations, not independent evidence**.

| Condition | X ones / 256 | Q ones / 256 |
| --- | ---: | ---: |
| H | 243 | 128 |
| F | 210 | 210 |
| A | 243 | 127 |

For illustration only: require both H and A to have X ≥ 230 and Q in [105, 151], and F to have Q outside that band. The table meets those thresholds by construction. If completed with one common adjustment, this uses 128 + 128 diagnostic shots and 3 × 2 × 256 verification shots: **1,792 total**, counting shared controls only once. If arms propose different adjustments, lock both first, then verify both on independently collected A and B observations against the shared controls. A different budget must be stated before running that design.

**Stop here.** Before scoring actual repairs, independently validate false-pass probability, power and physically meaningful tolerances. The positive control does not validate these cutoffs, blind performance, physical access, or agent advantage. No device or simulator run is part of this example.

**Background:** [IQM Ramsey experiment](https://docs.iqm.tech/4.8/iqm-exa-core/notebooks/experiment_basics.html#simple-example-recreate-t2-ramsey-experiment), [Qiskit RamseyXY](https://qiskit-community.github.io/qiskit-experiments/stubs/qiskit_experiments.library.characterization.RamseyXY.html), [frequency calibration on superconducting qubits](https://www.nature.com/articles/s41467-022-29287-4). The conventions, invented counts and illustrative thresholds above belong to this example, not to those sources.
