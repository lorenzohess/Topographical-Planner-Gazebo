"""Crops sent as bounds only (MapSource.fill) and scenario files from routes.json (routes.py)."""

import json
import math
import tomllib
from types import SimpleNamespace

import numpy as np

from lattice_loop.maps import LocalMap, MapSource
from lattice_loop.routes import scenario_text, write_scenarios


class Prmm:
    """In-memory PRMM with two headings on a 50 x 60 grid."""

    def __init__(self):
        rng = np.random.default_rng(0)
        self.meta = SimpleNamespace(cell_m=0.1)
        self.headings = (0, 90)
        self._lg = {h: rng.uniform(0, 3, (50, 60)).astype(np.float32) for h in self.headings}
        self._lr = {h: rng.uniform(0, 3, (50, 60)).astype(np.float32) for h in self.headings}

    def rho_lg(self, h):
        return self._lg[h]

    def rho_lr(self, h):
        return self._lr[h]


def source():
    return MapSource(Prmm(), SimpleNamespace(mu=np.full((50, 60), 0.7, np.float32)))


def test_bounds_only_crop_has_the_same_cells():
    src = source()
    for x, y in ((3.0, 2.5), (0.2, 0.1), (5.9, 4.9)):          # inside and at the edges
        full = src.crop(x, y, 1.2)
        bounds = src.crop(x, y, 1.2, layers=False)
        assert not bounds.has_layers and bounds.shape == full.shape
        assert (bounds.origin_col, bounds.origin_row) == (full.origin_col, full.origin_row)
        filled = src.fill(bounds)
        assert np.array_equal(filled.rho_lg, full.rho_lg)
        assert np.array_equal(filled.rho_lr, full.rho_lr)
        assert np.array_equal(filled.mu, full.mu)


def test_fill_keeps_a_crop_with_layers():
    src = source()
    lm = src.crop(3.0, 2.5, 1.0)
    assert src.fill(lm) is lm
    assert isinstance(lm, LocalMap) and lm.has_layers


def test_scenario_text_heading():
    t = tomllib.loads(scenario_text('s', 'd', 'r', 1.0, 2.0, math.radians(-90.0), 3.0, 4.0, 0.7, 'n'))
    assert t['start']['psi_deg'] == 180.0                      # yaw -90 deg (south) = compass 180 deg
    assert t['map']['dataset'] == 'd'


def test_write_scenarios_local_frame(tmp_path):
    pkg = tmp_path / 'm'
    (pkg / 'prmm' / 'ds').mkdir(parents=True)
    (pkg / 'terrain' / 'ds').mkdir(parents=True)
    (pkg / 'prmm' / 'ds' / 'ds_prmm.json').write_text(json.dumps({'cell_m': 0.1, 'origin_ros': [10.0, -100.0]}))
    (pkg / 'terrain' / 'ds' / 'params.json').write_text(json.dumps({'res': [1001, 1001]}))
    (pkg / 'routes.json').write_text(json.dumps({'origin_ros': [10.0, -100.0], 'routes': [
        {'id': 'a', 'start': [15.0, -95.0, 0.0], 'goal': [60.0, -20.0]},
        {'id': 'out', 'start': [15.0, -95.0, 0.0], 'goal': [500.0, -20.0]}]}))
    files = write_scenarios(pkg)
    assert [f.name for f in files] == ['ds_a.toml']
    t = tomllib.loads(files[0].read_text())
    assert (t['start']['x_m'], t['start']['y_m'], t['start']['psi_deg']) == (5.0, 5.0, 90.0)
    assert (t['goal']['x_m'], t['goal']['y_m']) == (50.0, 80.0)
