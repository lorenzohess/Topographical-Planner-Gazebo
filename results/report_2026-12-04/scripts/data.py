"""Loads results.csv of the final_* sweeps into one table.

Each sweep gives the fixed settings in spec.toml ([fixed]) and not in results.csv. This module
adds them, so that each row has mu, lam (costfield.risk_lambda), lam_t (tilt.risk_lambda),
speed, window, expansions and step_mode. Python 3.10 has no tomllib: the reader takes the simple
`key = value` lines of [fixed] only.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
SWEEPS = ROOT / 'results' / 'sweeps'

# Sweep -> (map, kind). kind: 'selected' = routes from the route search, 'random' = rand<n> routes.
SWEEP_INFO = {
    'final_l7_fixed': ('Level7', 'selected'),
    'final_e1_fixed': ('env1km', 'selected'),
    'final_small_fixed': ('Small maps', 'selected'),
    'final_l7_random': ('Level7', 'random'),
    'final_e1_random': ('env1km', 'random'),
    'final_l7_repeat': ('Level7', 'selected'),
    'final_l7_realtime': ('Level7', 'selected'),
    'final_e1_realtime': ('env1km', 'selected'),
    'final_l7_tilt_rand': ('Level7', 'random'),
    'final_e1_tilt_rand': ('env1km', 'random'),
    'final_small_lambda': ('Small maps', 'selected'),
    'final_e1_speed': ('env1km', 'selected'),
    'final_e1_budget': ('env1km', 'mixed'),
}
# Defaults of the loop when neither the grid nor [fixed] gives a value (docs/configuration.md).
DEFAULTS = {'step_mode': 'lockstep', 'planner.max_expansions': 5000.0, 'costfield.risk_weight': 4.0}
RENAME = {'costfield.risk_lambda': 'lam', 'tilt.risk_lambda': 'lam_t', 'window_m': 'window',
          'planner.max_expansions': 'expansions', 'costfield.risk_weight': 'risk_weight'}


def fixed(sweep):
    out, on = {}, False
    for line in (SWEEPS / sweep / 'spec.toml').read_text().splitlines():
        line = line.split('#')[0].strip()
        if line.startswith('['):
            on = line == '[fixed]'
            continue
        if on and '=' in line:
            k, v = [x.strip() for x in line.split('=', 1)]
            k, v = k.strip('"'), v.strip('"')
            try:
                v = float(v)
            except ValueError:
                pass
            out[k] = v
    return out


def load(sweep):
    d = pd.read_csv(SWEEPS / sweep / 'results.csv')
    fx = {**DEFAULTS, **fixed(sweep)}
    for k, v in fx.items():
        if k not in d.columns:
            d[k] = v
    if 'vehicle.speed_kmh' in fx and 'speed_kmh' in d.columns:
        d['speed_kmh'] = d['speed_kmh'].fillna(fx['vehicle.speed_kmh'])
    d = d.rename(columns=RENAME)
    d['sweep'] = sweep
    d['map'], d['kind'] = SWEEP_INFO[sweep]
    d['goal'] = d['outcome'] == 'goal'
    # m_lethal of the tilt check for the setting (docs/planner.md): m_safe - lam_t (m_safe - m_min).
    d['m_lethal'] = 1.5 - d['lam_t'] * 0.5
    return d


def load_all():
    return pd.concat([load(s) for s in SWEEP_INFO], ignore_index=True)


if __name__ == '__main__':
    a = load_all()
    print(a.groupby('sweep').size())
    print(a[['sweep', 'mu', 'lam', 'lam_t', 'speed_kmh', 'window', 'expansions', 'step_mode']]
          .groupby('sweep').agg(lambda s: sorted(s.dropna().unique().tolist())).to_string())
