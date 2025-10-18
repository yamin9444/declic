from __future__ import annotations
import pandas as pd

def simulate_tax_wrapper(gross_curve: pd.Series, wrapper: str, ps: float=0.172, pfu: float=0.30) -> dict:
    """Simple modèle: fiscalité appliquée en fin de période sur la plus-value.
    - PEA (>=5 ans): IR exonéré, PS dus (par défaut 17.2%).
    - CTO: PFU 30% (12.8% IR + 17.2% PS).
    """
    s = gross_curve.dropna()
    if s.empty:
        return {"net_curve": s, "tax_paid": 0.0, "net_gain": 0.0, "rate": 0.0}
    initial = float(s.iloc[0])
    final = float(s.iloc[-1])
    gain = max(0.0, final - initial)

    if wrapper.upper() == "PEA":
        tax_rate = ps
    else:  # CTO
        tax_rate = pfu
    tax_paid = gain * tax_rate
    net_final = final - tax_paid
    net_gain = net_final - initial
    # Scale curve linearly so that final equals net_final (pedagogic simplification)
    scale = net_final / final if final != 0 else 1.0
    net_curve = s * scale
    return {"net_curve": net_curve, "tax_paid": tax_paid, "net_gain": net_gain, "rate": tax_rate}
