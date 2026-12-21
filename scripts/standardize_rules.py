"""Standardization helpers for HarvestIQ procurement rules (Hetal Patel feedback)."""

MAN_TO_KG = 20.0
QTL_TO_KG = 100.0
MOISTURE_BENCHMARK_PCT = 12.0


def to_kg(weight: float, unit: str) -> float:
    """Convert Man, Qtl, or Kg weight values to Kg."""
    u = (unit or "").strip().lower()
    if u in {"kg", "kgs", "kilogram"}:
        return float(weight)
    if u in {"man", "maund"}:
        return float(weight) * MAN_TO_KG
    if u in {"qtl", "quintal"}:
        return float(weight) * QTL_TO_KG
    raise ValueError(f"Unsupported unit: {unit!r}")


def flag_moisture(moisture_pct: float | None, benchmark: float = MOISTURE_BENCHMARK_PCT) -> str:
    """Flag rows above the 12% moisture benchmark as 'High'."""
    if moisture_pct is None:
        return "Unknown"
    return "High" if float(moisture_pct) > benchmark else "Normal"


def apply_weight_deduction_pct(weight_kg: float, deduction_pct: float = 1.0) -> float:
    """Apply percentage deduction (e.g., '1%') as weight rather than price."""
    return float(weight_kg) * (1.0 - float(deduction_pct) / 100.0)


def net_buying_rate_excl_commission(rate_per_unit: float, commission_pct: float = 1.0) -> float:
    """Return net rate excluding the 1% broker commission."""
    return float(rate_per_unit) / (1.0 + float(commission_pct) / 100.0)
