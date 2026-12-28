# Attribution and license scope

The project’s original Rust and Python code and original prose in this source snapshot are under the [MIT License](LICENSE). That grant does **not** replace the license for the data, metadata or derived illustration.

| Files | Source and terms |
|---|---|
| `data/counts.u8`, `data/observed.json`, `data/observations.png`, and measured values, timings and derived summaries embedded in `prompts/d12/question.txt` and `prompts/d13/full-compact-prompt.txt` | Adapted from Fabrizio Berritta et al., *Operating a bistable qubit*: [original archive](https://doi.org/10.5281/zenodo.23424770), [paper](https://doi.org/10.1063/5.0340790). Data/documentation: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) per the archive README. |

Changes: extracted the feedback-off observations, summed ten shots per cell, made the row times relative to the first observation, and plotted the results. The illustration is a new rendering, not the paper's original figure. Published observations do not imply endorsement. The authors’ analysis code has separate MIT terms and is not distributed here.

The D7 prompt templates, D8 evaluator and the five D8 development fixtures are project-authored material under MIT. The D8 eval extracts the original selection, guard, packet and scoring functions without the workstation-specific inference/approval code. The optional CLI uses a local directory of user-supplied final answers.

Ising is the name of the evaluated NVIDIA model. No model weights, projector, chat template, raw model responses, NVIDIA instructional media, or vendor software are distributed or relicensed here. External sources retain their respective terms.
