---
name: royalty-waterfall
description: Model music royalty waterfalls, distributor fees, advance recoupment and artist-label revenue splits using exact cent arithmetic. Use to compare explicit music deal scenarios.
---

# Royalty Waterfall

Requires Python 3.9+. No network or extra packages. Use for scenario modeling, not legal interpretation or payment instructions.

1. Ask for gross revenue, currency, distributor fee percentage, outstanding recoupable advance and participant shares. Confirm the order: fee, capped advance, then net splits. If the contract differs, explain that this model is not applicable.
2. Execute the bundled script using its actual path: `python3 scripts/waterfall.py --gross 10000.00 --fee 20 --advance 1000.00 --split Artist:70 --split Label:30`. Pass user values as separate arguments, not interpolated shell code.
3. Report gross, fee, recoupment, remaining advance, net and participant payouts. Shares must total 100%. Use exact calculations, never model estimates.
4. Compare scenarios separately with identical currency and explicit assumptions. No predictions, legal entitlements or payment guarantees.
5. Keep agreements and statements local. Do not upload them, execute payments or modify contracts.

Reference: https://github.com/NeuroKai/royalty-waterfall. The bundled script mirrors the source snapshot.
