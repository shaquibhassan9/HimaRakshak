"""
Shared hydrology helper functions for HimaRakshak.

Converts river discharge (cubic meters per second, m3/s) from Open-Meteo's
Flood API into an estimated river water stage/level (meters) using a
standard, deterministic stage-discharge power relation:

    H = base_stage_m + coeff * (max(Q, 0.0) ** exponent)

Keeping this formula in one shared module guarantees that Step 3 historical
feature engineering and Step 5 live Open-Meteo river feeds convert
river_discharge -> river_level_m in the exact same way.
"""

from typing import Union
import numpy as np
import pandas as pd

# Deterministic stage-discharge rating curve parameters calibrated for
# Himalayan / Uttarakhand river corridors:
#   Q = 0 m3/s    -> 0.80 m (channel bed datum)
#   Q = 30 m3/s   -> ~2.44 m (normal dry-season flow)
#   Q = 200 m3/s  -> ~4.29 m (elevated monsoon flow)
#   Q = 600 m3/s  -> ~6.22 m (high flood warning stage)
#   Q = 1500 m3/s -> ~8.63 m (severe flood stage)
BASE_STAGE_M = 0.80
RATING_COEFF = 0.42
RATING_EXPONENT = 0.40


def discharge_to_river_level_m(
    discharge_m3s: Union[float, int, np.ndarray, pd.Series],
) -> Union[float, np.ndarray, pd.Series]:
    """
    Convert river discharge (m3/s) into estimated river stage height (meters).

    Supports both a single float (for live API responses in Step 5) and a
    NumPy array or Pandas Series (for vectorized historical training in Step 3).
    """
    if isinstance(discharge_m3s, pd.Series):
        safe_q = discharge_m3s.fillna(0.0).clip(lower=0.0)
        return (BASE_STAGE_M + RATING_COEFF * (safe_q ** RATING_EXPONENT)).round(4)

    if isinstance(discharge_m3s, np.ndarray):
        safe_q = np.clip(np.nan_to_num(discharge_m3s, nan=0.0), 0.0, None)
        return np.round(BASE_STAGE_M + RATING_COEFF * np.power(safe_q, RATING_EXPONENT), 4)

    safe_q = max(float(discharge_m3s), 0.0)
    return round(BASE_STAGE_M + RATING_COEFF * (safe_q ** RATING_EXPONENT), 4)
