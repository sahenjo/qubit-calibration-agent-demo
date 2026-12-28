# What did Ising see?

I tried NVIDIA Ising Calibration on qubit measurement plots to see when its advice was useful. On five simulated development cases, changing the instructions improved its best strict score to **4/5**. On a real, previously published dataset it called an unstable signal stable. These are small experiments out of curiosity, not an automated hardware repair.

- [The evaluations](RESULTS.md): prompt changes, the physics-only comparison, and the difference between Q3 and Q4.
- [The observed data](data/observations.png): the top panel pools all measurements; the lower one preserves the order they were taken.
- [Sources and licenses](NOTICE.md): the code and the data have different terms.

## Try it

The main runnable experiment is the five-case D8 comparison:
```sh
python3 -B eval/replay.py
python3 -B -m unittest discover -s eval -p 'test_*.py'
python3 -B eval/replay.py --prompt case03
```
The baseline scores **5/5** on the original development inputs. To try your own model, give it only the output of `--prompt` for cases 02, 03 and 04, in separate conversations. Save only its final two-line answers as `case02.txt`, `case03.txt` and `case04.txt` in a separate directory; run `python3 -B eval/replay.py --answers /path/to/answers`. The two decisive cases never ask an advisor. The offline scorer applies the proposed probe to the stored simulated follow-up; it makes no network or hardware calls. The code, input cases, scores and future probe results are public, so these are **development examples, not a new blind test**.

The original local runner depended on approved private run manifests and frozen vendor assets. That runner, historical raw answers and model weights are not in this distribution. Running the evaluator alone does not reproduce the model’s 4/5 result.

With Python 3 and the files in this repository, run:

```sh
python3 verify_data.py
```

This checks all 37,500 feedback-off counts against the published bundle's hashes and recomputes all 75 column totals. It doesn't call a model or score an answer.

For a separate hand-worked calibration example, use the Rust toolchain named in `rust-toolchain.toml`:

```sh
cargo test --locked --offline
cargo run --locked --offline -- initial 105
cargo run --locked --offline -- after-q 105 104
```

The example first asks for another measurement, then proposes raising the drive by 1.0 MHz. The counts were chosen by hand; the proposal isn't a verified correction. [Case 01](docs/case-01.md) explains the sign convention and the limits of the example. Neither Rust command reruns the historical Ising experiments. No GPU, account, weights or quantum computer are required once the toolchain is installed.

I’m not a quantum specialist. The numbers below are observations from these cases; my interpretation may be wrong. Start with the original [paper](https://doi.org/10.1063/5.0340790) if you want to check the physics.
