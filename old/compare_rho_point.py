"""The stage 4 runs (rho at the rear axle) against the same runs with rho at the leading edge
(<run>_lead) and at the leading edge with the PRMM heading index = yaw (<run>_leadyaw).

    python3 results/stop_diagnostics.py results/runs/*_lead results/runs/*_leadyaw   # impact.json for stuck runs
    python3 old/compare_rho_point.py > results/rho_point_compare.md
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / 'results'
BASES = [f'{sc}_{r}_mu{m}' for r in ('norocks', 'rocks') for m in ('07', '05', '03') for sc in ('swne', 'nwse')]
VARIANTS = (('', 'ρ at the rear axle (stage 4)'), ('_lead', 'leading edge'), ('_leadyaw', 'leading edge, h = yaw'))


def cell(name):
    d = HERE / 'runs' / name
    f = d / 'metrics.json'
    if not f.exists():
        return 'not run', ''
    m = json.loads(f.read_text())
    out = f"**{m['outcome']}** {m.get('driven_m', '—')} m"
    if m.get('reverse_m'):
        out += f", {m['reverse_m']} m rev."
    note = ''
    imp = d / 'impact.json'
    if m['outcome'] != 'goal' and imp.exists():
        i = json.loads(imp.read_text())
        i = i.get('last_impact', i)                  # the impact that stopped it
        near = {k: v for k, v in i.get('rock_height_near_wheels_at_impact_m', {}).items() if v > 0.05}
        rho = i.get('worst_rho_at_wheels_at_impact', {})
        if near:
            w, h = max(near.items(), key=lambda kv: kv[1])
            note = f"{name}: stopped by the impact at t {i['t']} s, ({i['x']}, {i['y']}): {h} m rock at the {w.replace('_', '-')} wheel, worst ρ there {rho.get(w)}"
        else:
            note = f"{name}: stopped by the impact at t {i['t']} s, ({i['x']}, {i['y']}): no rock over 5 cm at the wheels"
    return out, note


def main():
    print('| Run | ' + ' | '.join(h for _, h in VARIANTS) + ' |')
    print('|' + '---|' * (len(VARIANTS) + 1))
    notes = []
    for b in BASES:
        cells = []
        for suf, _ in VARIANTS:
            c, n = cell(b + suf)
            cells.append(c)
            if n:
                notes.append(n)
        print(f'| {b} | ' + ' | '.join(cells) + ' |')
    if notes:
        print('\nStuck runs (`results/stop_diagnostics.py`):\n')
        for n in notes:
            print(f'- {n}')


if __name__ == '__main__':
    main()
