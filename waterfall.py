"""Royalty waterfall simulator for independent music deals.

Models the order money actually moves in a distribution or label deal:

    gross revenue
      -> distributor / platform fee (%)
      -> recoupment of an advance (capped at what is owed)
      -> net split between participants (%)

All math is done in integer cents with largest-remainder allocation, so
payouts always add up exactly. No rounding drift, no lost cent.

Dependency-free. Python 3.9+.

Examples:
    >>> result = simulate(100_000, fee_percent=20, advance_cents=10_000,
    ...                   splits={"Artist": 70, "Label": 30})
    >>> result["distributor_fee_cents"]
    20000
    >>> result["recouped_cents"]
    10000
    >>> result["payouts_cents"]
    {'Artist': 49000, 'Label': 21000}
    >>> result["advance_remaining_cents"]
    0
"""

from __future__ import annotations

import argparse
import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction


def _allocate(total_cents: int, weights: dict[str, Decimal]) -> dict[str, int]:
    """Split ``total_cents`` by percentage weights, exact to the cent."""
    if any(not value.is_finite() or not 0 <= value <= 100 for value in weights.values()):
        raise ValueError("Each split must be finite and between 0 and 100")
    exact = {name: Fraction(value) for name, value in weights.items()}
    weight_sum = sum(exact.values())
    if weight_sum != Decimal(100):
        raise ValueError(f"split percentages must add up to 100, got {weight_sum}")
    raw = {name: (total_cents * pct / 100) for name, pct in exact.items()}
    floors = {name: int(value) for name, value in raw.items()}
    leftover = total_cents - sum(floors.values())
    # Hand the leftover cents to the largest fractional remainders first.
    order = sorted(raw, key=lambda name: raw[name] - floors[name], reverse=True)
    for name in order[:leftover]:
        floors[name] += 1
    return floors


def simulate(
    gross_cents: int,
    *,
    fee_percent: float | Decimal = 0,
    advance_cents: int = 0,
    splits: dict[str, float | Decimal],
) -> dict:
    """Run one royalty period through the waterfall.

    Args:
        gross_cents: Revenue before any deduction, in cents. Must be >= 0.
        fee_percent: Distributor/platform fee, 0 to 100.
        advance_cents: Unrecouped advance balance, in cents. Recoupment is
            capped at the balance and at the money available after the fee.
        splits: Participant name -> percentage of the net. Must total 100.

    Returns:
        A dict with every stage in cents: distributor fee, recouped amount,
        remaining advance, net distributable, and per-participant payouts.
    """
    if type(gross_cents) is not int or gross_cents < 0:
        raise ValueError("gross_cents cannot be negative")
    if type(advance_cents) is not int or advance_cents < 0:
        raise ValueError("advance_cents cannot be negative")
    try:
        fee = Decimal(str(fee_percent))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid fee percentage") from exc
    if not fee.is_finite() or fee < 0 or fee > 100:
        raise ValueError("fee_percent must be between 0 and 100")
    if not splits:
        raise ValueError("at least one split participant is required")

    fee_cents = round(gross_cents * Fraction(fee) / 100)
    after_fee = gross_cents - fee_cents
    recouped = min(advance_cents, after_fee)
    net = after_fee - recouped
    if any(not isinstance(name, str) or not name.strip() for name in splits):
        raise ValueError("Participant names must be nonempty")
    try:
        weights = {name: Decimal(str(pct)) for name, pct in splits.items()}
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid split percentage") from exc
    payouts = _allocate(net, weights)

    return {
        "gross_cents": gross_cents,
        "distributor_fee_cents": fee_cents,
        "after_fee_cents": after_fee,
        "recouped_cents": recouped,
        "advance_remaining_cents": advance_cents - recouped,
        "net_distributable_cents": net,
        "payouts_cents": payouts,
    }


def _to_cents(value: str) -> int:
    # Parse exact cents without rounding through the active Decimal context.
    if not re.fullmatch(r"[+]?(?:[0-9]+(?:[.][0-9]{0,2})?|[.][0-9]{1,2})", value):
        raise argparse.ArgumentTypeError("expected a nonnegative amount with at most two decimal places")
    whole, _, fraction = value.lstrip("+").partition(".")
    return int(whole or "0") * 100 + int(fraction.ljust(2, "0"))


def _percentage(value: str) -> Decimal:
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("invalid percentage") from exc
    if not number.is_finite() or not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("expected a percentage from 0 to 100")
    return number


def _parse_split(value: str) -> tuple[str, Decimal]:
    name, sep, pct = value.rpartition(":")
    if not sep or not name.strip():
        raise argparse.ArgumentTypeError("split must look like 'Artist:70'")
    return name.strip(), _percentage(pct)


def _fmt(cents: int) -> str:
    return f"{cents // 100:,}.{cents % 100:02d}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Simulate a royalty waterfall.")
    parser.add_argument("--gross", required=True, type=_to_cents, help="gross revenue, e.g. 10000.00")
    parser.add_argument("--fee", type=_percentage, default=Decimal(0), help="distributor fee percent")
    parser.add_argument("--advance", type=_to_cents, default=0, help="unrecouped advance balance")
    parser.add_argument(
        "--split", action="append", required=True, type=_parse_split,
        help="participant split, repeatable, e.g. --split Artist:70 --split Label:30",
    )
    args = parser.parse_args(argv)

    if len(dict(args.split)) != len(args.split):
        parser.error("Duplicate participant names")
    try:
        result = simulate(
            args.gross,
            fee_percent=args.fee,
            advance_cents=args.advance,
            splits=dict(args.split),
        )
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Gross revenue:        {_fmt(result['gross_cents'])}")
    print(f"Distributor fee:     -{_fmt(result['distributor_fee_cents'])}")
    print(f"Advance recouped:    -{_fmt(result['recouped_cents'])}")
    if result["advance_remaining_cents"]:
        print(f"Advance remaining:    {_fmt(result['advance_remaining_cents'])}")
    print(f"Net distributable:    {_fmt(result['net_distributable_cents'])}")
    for name, cents in result["payouts_cents"].items():
        print(f"  {name}: {_fmt(cents)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
