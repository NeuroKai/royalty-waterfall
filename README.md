<p align="center"><a href="https://github.com/NeuroKai"><img src="https://raw.githubusercontent.com/NeuroKai/NeuroKai/main/brand/social-royalty-waterfall.svg" alt="royalty-waterfall | NeuroKai" width="100%"></a></p>

# Royalty Waterfall

**Open-source music royalty calculator and independent music deal simulator.**

[![PyPI](https://img.shields.io/pypi/v/royalty-waterfall)](https://pypi.org/project/royalty-waterfall/) [![CI](https://github.com/NeuroKai/royalty-waterfall/actions/workflows/tests.yml/badge.svg)](https://github.com/NeuroKai/royalty-waterfall/actions/workflows/tests.yml)

[Try the browser calculator](https://neurokai.github.io/royalty-waterfall/) · [Releases](https://github.com/NeuroKai/royalty-waterfall/releases) · [CI results](https://github.com/NeuroKai/royalty-waterfall/actions) · [Report an issue](https://github.com/NeuroKai/royalty-waterfall/issues) · [Tutorial: why royalty splits lose cents](https://dev.to/neurokai/why-royalty-splits-lose-cents-and-how-to-model-a-waterfall-in-exact-integer-cents-3m45)

The browser calculator supports a two-participant scenario and explicit fee and recoupment assumptions. The Python library supports multiple participants and remains the reference implementation. No contract interpretation or guarantee of payment is implied.

Open, dependency-free simulator for the order money actually moves in an
independent music deal:

```text
gross revenue
  -> distributor / platform fee (%)
  -> recoupment of an advance (capped at what is owed)
  -> net split between participants (%)
```

Every stage is computed in integer cents with largest-remainder allocation,
so payouts always add up exactly. No rounding drift, no lost cent, no
spreadsheet quietly eating money between tabs.

Built and maintained by [NeuroKai](https://github.com/NeuroKai), an independent open-source project focused on music business infrastructure,
including distribution fees, advances and royalty splits.

## Why this exists

Artists sign deals they cannot model. A 70/30 split sounds simple until a
20% distributor fee and an unrecouped advance sit in front of it, and nobody
can answer the only question that matters: "if the song makes 10,000, what
lands in my account?" This tool answers that in one command, before the
contract is signed, not after the first statement arrives.

## Install

```bash
pip install royalty-waterfall
```

Also on [PyPI](https://pypi.org/project/royalty-waterfall/).

## Usage

```bash
python3 waterfall.py --gross 10000.00 --fee 20 --advance 1000.00 \
  --split Artist:70 --split Label:30
```

```text
Gross revenue:        10,000.00
Distributor fee:     -2,000.00
Advance recouped:    -1,000.00
Net distributable:    7,000.00
  Artist: 4,900.00
  Label: 2,100.00
```

As a library:

```python
from waterfall import simulate

result = simulate(
    100_000,                 # gross, in cents
    fee_percent=20,          # distributor fee
    advance_cents=10_000,    # unrecouped advance balance
    splits={"Artist": 70, "Label": 30},
)
print(result["payouts_cents"])  # {'Artist': 49000, 'Label': 21000}
```

## Calculation policy

Amounts are nonnegative integer cents. Percentages must be finite, between 0 and 100, and splits must total exactly 100. Fee rounding is nearest cent, ties to even; net payouts use exact rational largest-remainder allocation (ties follow participant input order). This is a scenario model, not contract interpretation.

## Reproduce seven synthetic deals

[Download the inputs and expected results](examples/scenarios.json). The browser and Python test suites use the same examples for zero revenue, both fee rounding ties, an outstanding advance, fractional percentages, a large integer and the example above.

Each `input` contains gross amount, fee percentage, advance amount and artist percentage, in that order. The label gets the rest. The `expected_cents` values are gross, fee, amount recouped, net, artist payout, label payout and advance remaining. All numbers are strings to preserve precision when parsing JSON. The amounts are fictional.

In the source checkout, the CLI accepts nonnegative decimal amounts with up to two fractional digits. Sub-cent inputs and scientific notation are rejected. Invalid inputs exit with code 2. The Python library takes integer cents.

## Tests

```bash
python3 -m unittest discover -s tests
python3 -m doctest waterfall.py
```

No dependencies. Python 3.9+.

## Roadmap

- Producer points taken from the artist share
- Multiple advances with different recoupment rates
- CSV statements in, per-participant report out
- Cross-collateralization between releases

## Help validate this model

Use synthetic values to reproduce a scenario. If a calculation differs from your expectation, open an issue with the inputs, expected result, actual result and version. Do not share contracts, statements or personal data. Independent validation is welcome.

## License

MIT

## Agent Skill

Copy the complete `skills/royalty-waterfall` folder into `~/.agents/skills/` (Codex) or `~/.claude/skills/` (Claude Code), after reviewing it. Start a new session and invoke the skill. See [SKILL.md](skills/royalty-waterfall/SKILL.md).
