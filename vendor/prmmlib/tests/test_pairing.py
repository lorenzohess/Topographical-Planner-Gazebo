"""Pairing a PRMM with its terrain."""

import dataclasses

import pytest

import prmmlib
from prmmlib import Grid, PairingError, pair, pairing_issues


def test_the_real_pair_verifies(prmm, terrain):
    pair(prmm, terrain)
    assert pairing_issues(prmm, terrain) == []


def test_sidecar_terrain_field_is_not_resolved(prmm):
    """It is a cwd-relative string valid only from make_prmm.py's working
    directory. Provenance only -- the caller supplies the terrain path."""
    assert prmm.meta.terrain_provenance == "../simran-data/terrain_0100"
    assert not hasattr(prmm, "terrain")


def test_shape_mismatch_is_caught(prmm, terrain):
    wrong = prmmlib.Terrain(
        terrain.source, terrain.params, Grid(shape=(500, 500), cell_m=0.1)
    )
    with pytest.raises(PairingError, match="shape"):
        pair(prmm, wrong)


def test_cell_size_mismatch_is_caught(prmm, terrain):
    wrong = prmmlib.Terrain(
        terrain.source, terrain.params, Grid(shape=terrain.shape, cell_m=0.25)
    )
    with pytest.raises(PairingError, match="cell size"):
        pair(prmm, wrong)


def test_uncovered_heading_is_caught(prmm, terrain):
    params = dict(terrain.params, headings_deg=[0, 30, 60])
    wrong = prmmlib.Terrain(terrain.source, params, terrain.grid)
    with pytest.raises(PairingError, match="headings"):
        pair(prmm, wrong)


def test_all_issues_reported_not_just_the_first(prmm, terrain):
    params = dict(terrain.params, headings_deg=[0])
    wrong = prmmlib.Terrain(terrain.source, params, Grid(shape=(10, 10), cell_m=0.5))
    assert len(pairing_issues(prmm, wrong)) == 3


def test_regenerated_terrain_is_the_hole_we_cannot_close(prmm, terrain):
    """terrain-source.md 5.1. A terrain regenerated in place under the same name
    pairs silently. Documenting the gap so it is not mistaken for coverage --
    when the sidecar grows a source digest, this test should start failing."""
    assert "source_digest" not in prmm.meta.extra
    assert pairing_issues(prmm, terrain) == []


def test_meta_is_frozen(prmm):
    with pytest.raises(dataclasses.FrozenInstanceError):
        prmm.meta.cell_m = 0.2
