"""Vehicle quantities derived from config/vehicle.toml. Nothing here is hand-entered.

Turning limits, numbered as in lit-review/vehicle-dynamics/presentation/slides.tex:
  1a kinematic     Ackermann geometry (Wong Fig. 5.2): the radius the steering linkage allows,
                   independent of speed. Radius of the rear-axle centre, the lattice reference point.
  1b steady-state  R = (L + K_us v^2 / g) / delta_f,max (Wong Eq. 5.17; Rill Eq. 9.148 is the same
                   model). Small steer angles only (Wong p. 341). Wong measures R to the CG; the
                   planner compares it with the rear-axle path, which is 1-2 % tighter at these radii.
  2  friction      sliding begins at a_y = mu g (Rill Eq. 9.61)
  3  rollover      the inner wheels lift off at a_y^T = (s/2) / h * g (Rill Eq. 9.62, static
                   stability factor (s/2)/h, Eq. 9.64)
Lateral acceleration on a path is a_y = v^2 kappa (Rill Eq. 9.142), with kappa the curvature of
the rear-axle path. Several inputs are placeholders (config/vehicle.toml says which).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np


def speed_mps(v: dict[str, Any]) -> float:
    return v["speed_kmh"] / 3.6


def max_steer_bicycle_rad(v: dict[str, Any]) -> float:
    """Single-track (bicycle) equivalent of the maximum steering angle.
    "inner_wheel": the Ackermann inner front wheel is at max_steer_deg. The equivalent angle
    satisfies cot(delta) = (cot delta_i + cot delta_o) / 2 = cot delta_i + B / (2L) (Wong Eq. 5.1)."""
    d = math.radians(v["max_steer_deg"])
    kind = v["max_steer_is"]
    if kind == "bicycle":
        return d
    if kind == "inner_wheel":
        return math.atan(1.0 / (1.0 / math.tan(d) + v["track_width_m"] / (2.0 * v["wheelbase_m"])))
    raise ValueError(f"max_steer_is must be bicycle or inner_wheel, not {kind!r}")


def kinematic_radius(v: dict[str, Any]) -> float:
    """Model 1a: rear-axle-centre radius at full lock, L cot(delta) = L cot(delta_i) + B/2 (Wong Fig. 5.2)."""
    return v["wheelbase_m"] / math.tan(max_steer_bicycle_rad(v))


def understeer_coefficient(v: dict[str, Any]) -> float:
    """K_us = W_f / C_af - W_r / C_ar (Wong Eq. 5.10), rad. W_f, W_r: static normal load on each
    front, rear tire; C_af, C_ar: cornering stiffness of each front, rear tire."""
    L, l1 = v["wheelbase_m"], v["cg_to_front_axle_m"]
    weight = v["mass_kg"] * v["gravity_mps2"]
    w_f = weight * (L - l1) / (2.0 * L)
    w_r = weight * l1 / (2.0 * L)
    return w_f / v["cornering_stiffness_front_n_per_rad"] - w_r / v["cornering_stiffness_rear_n_per_rad"]


def steady_state_radius(v: dict[str, Any]) -> float:
    """Model 1b: tightest steady-state radius at the vehicle speed, (L + K_us v^2 / g) / delta_f,max
    (Wong Eq. 5.17), with delta_f,max the bicycle-equivalent angle."""
    R = (v["wheelbase_m"] + understeer_coefficient(v) * speed_mps(v) ** 2 / v["gravity_mps2"]) \
        / max_steer_bicycle_rad(v)
    if R <= 0:
        raise ValueError("model 1b has no steady-state turn: the vehicle oversteers and the speed is at or "
                         "above its critical speed sqrt(g L / -K_us) (Wong Eq. 5.13)")
    return R


def geometric_radius(v: dict[str, Any], model: str) -> float:
    if model == "kinematic":
        return kinematic_radius(v)
    if model == "steady_state":
        return steady_state_radius(v)
    raise ValueError(f"geometric model must be kinematic or steady_state, not {model!r}")


def rollover_accel(v: dict[str, Any]) -> float:
    """Model 3: a_y^T = (s/2) / h * g, the lateral acceleration at which the inner wheels lift off."""
    return v["track_width_m"] / 2.0 / v["cg_height_m"] * v["gravity_mps2"]


def lateral_accel_limit(v: dict[str, Any], mu):
    """Whichever of model 2 (mu g) and model 3 (a_y^T) is lower (Rill Eq. 9.63). mu may be an array."""
    return np.minimum(np.asarray(mu) * v["gravity_mps2"], rollover_accel(v))


def dynamic_radius(v: dict[str, Any], mu: float) -> float:
    """Tightest radius at the vehicle speed that neither slides on friction mu nor rolls over."""
    return speed_mps(v) ** 2 / float(lateral_accel_limit(v, mu))


def summary(v: dict[str, Any], design_mu: float) -> dict[str, float]:
    return {
        "speed_mps": speed_mps(v),
        "max_steer_bicycle_deg": math.degrees(max_steer_bicycle_rad(v)),
        "R_kinematic_m": kinematic_radius(v),
        "K_us_rad": understeer_coefficient(v),
        "R_steady_state_m": steady_state_radius(v),
        "a_rollover_mps2": rollover_accel(v),
        "static_stability_factor": v["track_width_m"] / 2.0 / v["cg_height_m"],
        "design_mu": design_mu,
        "R_dynamic_design_m": dynamic_radius(v, design_mu),
    }


def footprint(v: dict[str, Any]) -> dict[str, float]:
    """Wheel envelope relative to the reference point (rear-axle centre, as in the bicycle model
    that gives the kinematic radius). Body dimensions are not documented, so this is wheels only:
    front = L + r, rear = r, half width = (t_b + w_t) / 2. t_b is a placeholder."""
    return {
        "front_m": v["wheelbase_m"] + v["tire_radius_m"],
        "rear_m": v["tire_radius_m"],
        "half_width_m": (v["track_width_m"] + v["tire_width_m"]) / 2.0,
        "wheelbase_m": v["wheelbase_m"],
        "tire_radius_m": v["tire_radius_m"],
        "tire_width_m": v["tire_width_m"],
        "track_width_m": v["track_width_m"],
    }
