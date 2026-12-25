# SuperCon Tc — Chemical-Family Generalization Audit

Reproducible generalization audit of machine-learning critical temperature ($T_c$) prediction on **21,263** superconductor records (**15,164** unique compositions) from the public [UCI SuperCon dataset](https://doi.org/10.24432/C53P47), contrasting standard random splits against strict composition-grouped and **leave-chemical-family-out** splits.

## Key Verified Results

| Evaluation Split | MAE | 95% Confidence Interval |
|---|---:|---:|
| Random row split | **5.09 K** | 4.93–5.26 K |
| Composition-grouped split | **5.25 K** | 5.10–5.41 K |
| **Leave-chemical-family-out split** | **24.27 K** | **23.60–25.00 K** |

### Main Findings
1. **Composition leakage vs domain-transfer collapse:** `37.1%` of random test rows shared an exact composition with the training set. Removing exact composition overlap increased MAE by only `+0.16 K`, whereas holding out entire chemical families increased MAE nearly **5×** (to `24.27 K`), persisting even when training set sizes were matched.
2. **Cuprate dominance:** The `Cu–O` family accounts for **`85.8%`** of the observed cross-family error increase, demonstrating that strong random-split accuracy on SuperCon reflects interpolation within known families rather than out-of-domain discovery.
3. **Full verification:** Pre-registered protocol (`PROTOCOL.md`, `PROTOCOL.sha256`), deviations log (`DEVIATIONS.md`), and **48/48** SHA-256 verified artifacts.

## Interactive Reports & Documentation (Offline)
- **[`LECTURA.html`](LECTURA.html)** — Self-contained visual report with embedded figures.
- **[`visor.html`](visor.html)** — Offline interactive explorer filtering predictions by split design, chemical family, model, seed, and formula.
- **[`NOTE.md`](NOTE.md)** — Concise academic research note.
- **[`INFORME.md`](INFORME.md)** — Full technical report.

## Reproduction
```bash
pip install -r requirements.txt
python verify.py
```

## Author
Daniel Javier Castrillón Pertuz — Independent Scientific Computing Research (`github.com/danielcadev`).
