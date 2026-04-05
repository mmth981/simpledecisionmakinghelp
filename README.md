# Simple Decision Making Help

A rule-based, multi-criteria decision support tool that works for any decision: career, health, finance, personal, or anything else.

## Features

- Interactive decision-making tool
- Universal scoring criteria that apply to any situation
- Feasibility filtering
- Energy-aware advice
- Uncertainty detection

## How to Run

1. Open this repository in GitHub Codespaces or your terminal
2. From the repo root, run:
   ```bash
   python decision_engine.py
   ```
   If your system uses `python3` instead, run:
   ```bash
   python3 decision_engine.py
   ```
3. Follow the interactive prompts to input your decision criteria and options

## What it does

The script asks for your objective, energy level, feasibility threshold, and option scores. It then filters out low-feasibility choices, calculates weighted scores, ranks the remaining options, and recommends the strongest choice.

## Scoring Criteria

- **Impact**: How much does this move you toward your goal? (weight: 0.30)
- **Feasibility**: How realistically can you execute this? (weight: 0.25)
- **Benefit**: Practical/financial/personal gain (weight: 0.20)
- **Time**: Light commitment (higher = less time needed) (weight: 0.15)
- **Risk**: How risky is this option? (subtracted - lower is better) (weight: 0.10)

## Requirements

- Python 3.6+
- No external dependencies required

## License

This project is licensed under the terms in the `LICENSE` file included in this repository.