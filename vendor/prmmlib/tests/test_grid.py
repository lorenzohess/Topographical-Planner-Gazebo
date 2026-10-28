"""Index conventions. Row is y, column is x, no half-cell offset."""

import numpy as np
import pytest

from prmmlib import Grid


@pytest.fixture
def g():
    return Grid(shape=(1000, 1000), cell_m=0.1)


def test_origin_has_no_half_cell_offset(g):
    """Cell (0, 0) is centred at world (0.0, 0.0) exactly."""
    assert g.world_to_index(0.0, 0.0) == (0, 0)
    assert g.index_to_world(0, 0) == (0.0, 0.0)


def test_row_is_y_column_is_x(g):
    """The single most common way to get this wrong."""
    row, col = g.world_to_index(x_m=1.0, y_m=5.0)
    assert (row, col) == (50, 10)
    x, y = g.index_to_world(row=50, col=10)
    assert (x, y) == pytest.approx((1.0, 5.0))


def test_round_trips(g):
    for row, col in [(0, 0), (1, 0), (0, 1), (500, 500), (999, 999)]:
        x, y = g.index_to_world(row, col)
        assert g.world_to_index(x, y) == (row, col)


def test_vectorised(g):
    xs = np.array([0.0, 1.0, 99.9])
    ys = np.array([0.0, 5.0, 99.9])
    rows, cols = g.world_to_index(xs, ys)
    assert np.array_equal(rows, [0, 50, 999])
    assert np.array_equal(cols, [0, 10, 999])


def test_bounds(g):
    assert g.in_bounds(0, 0)
    assert g.in_bounds(999, 999)
    assert not g.in_bounds(1000, 0)
    assert not g.in_bounds(-1, 0)
    assert np.array_equal(g.in_bounds(np.array([0, 1000]), np.array([0, 0])), [True, False])


def test_centre_and_edge_extents_differ_by_half_a_cell(g):
    """Using the centre extent to render an image puts every cell half a cell
    off, because a pixel is an area and a centre is a point."""
    cx0, cx1, _, _ = g.extent_centres()
    ex0, ex1, _, _ = g.extent_edges()
    assert (cx0, cx1) == pytest.approx((0.0, 99.9))
    assert (ex0, ex1) == pytest.approx((-0.05, 99.95))
    assert ex1 - ex0 == pytest.approx(100.0)
    assert cx1 - cx0 == pytest.approx(99.9)
