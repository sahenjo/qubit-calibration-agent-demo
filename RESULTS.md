# What changed in the evaluations?

### Asking for one decision

On ten simulated plots, each evaluated twice, the local Q3 model got the top diagnosis right in 11 of 20 responses; seven met the full rubric. In a separate five-case comparison, adding numerical summaries to the plot left the top diagnosis at 1/5 in both conditions. Correctly reading a number was not the same as making the right decision.

I then changed the prompt on **the same five development examples**. The stricter rubric checked the explanation and proposed action as well as the diagnosis. Versions 6 and 7 also changed the input to text only, so this is not a controlled comparison of wording alone. Version 2 made numeric thresholds explicit; the model picked the right diagnosis on all five but still failed two strict checks. Version 8 met four strict checks. The table counts only actual responses.

| Prompt | Correct diagnosis | Passed all checks |
|---|---:|---:|
| v1 | 3/5 | 3/5 |
| v2 | 5/5 | 3/5 |
| v3 | 3/4 | 2/4 |
| v4 | 5/5 | 3/5 |
| v5 | 4/5 | 2/5 |
| v6 | 4/5 | 3/5 |
| v7 | 3/5 | 1/5 |
| v8 | 4/5 | 4/5 |

[Read the original eight prompt templates](prompts/d7/). The v8 base is identical to v2; its [final check](prompts/d7/v8/final-check.txt) came **after** the observations. These are instructions, not private run manifests or model answers. One v3 response was not generated. These 39 responses do not establish held-out accuracy. On a separate five-case decision comparison, a physics controller alone scored 5/5; adding Ising scored 4/5.

### A signal that switched while it was being measured

In Berritta and colleagues' published feedback-off measurements, two fitted fringe frequencies (2.015 and 2.370 MHz) alternate. The changes occur around 75 and 110 seconds. A single curve pooling the full run hides them. These are unsigned fringe frequencies, not signed instructions for retuning hardware.

[Exact pre-action question](prompts/d12/question.txt), paired with [this plot](data/observations.png). In the frozen test, Q3 saw the plot plus a numerical summary and judged the signal stable. The physics comparator called for checking which regime was active. Decision score: Ising **0/1**, comparator **1/1**. One dataset is not a general benchmark. To rebuild the measured counts from scratch, obtain the paper’s archived ZIP from the DOI in the notice and place a copy named `source.zip` in a new empty directory. Run `python3 -B eval/extract_original_archive.py /path/to/that/directory` (do not use `-O`); the original project extractor rejects a mismatched file hash and creates `counts.u8` and `observed.json` exclusively. Compare with the distributed data checksums.

### What changed with quantization?

In a later exploratory test, **both models received the same 26,031-token text input**, including every count and all 500 row times. Same model checkpoint, seed and temperature, different weight quantization. No plot in either prompt. [The exact shared text packet](prompts/d13/full-compact-prompt.txt) includes the fitted mode summary as well as a lossless table; the model was interpreting supplied measurements **and numerical fits**, not discovering frequencies from raw counts alone.

| Local quantization | What the answer got right | What it missed |
|---|---|---|
| Q3_K_S | Flagged instability and a late change. | Explained it as a phase flip and missed the earlier switch. |
| Q4_K_M | Identified two frequency regimes and suggested further checks. | Lower frequency estimate was off; did not locate both transitions or implement feedback. |

The less compressed version gave the better explanation on this one input. That is not evidence that Q4 always helps. Nor did an agent repair anything: a separate reanalysis of **the authors’ historical feedback** found a 52.53% relative reduction in mean gate infidelity across 998 matched rows. The before/after experiment was theirs. The feedback-on records and model outputs are not part of this source distribution; consult the [original dataset](https://doi.org/10.5281/zenodo.23424770).
