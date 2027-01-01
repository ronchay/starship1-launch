import numpy as np
import pytest

import thrust_from_video as m


def test_atmosphere_matches_the_standard_tables():
    for h, p, rho in ((0, 101325, 1.225), (11e3, 22632, 0.3639), (20e3, 5475, 0.0880), (32e3, 868, 0.01322)):
        assert m.atmosphere(h) == (pytest.approx(p, rel=0.01), pytest.approx(rho, rel=0.01))


def test_vacuum_specific_impulse_matches_the_published_value():
    vacuum = (m.THRUST + m.P0 * m.A_EXIT) / (m.MDOT * m.G0)
    assert vacuum == pytest.approx(347, abs=2)


def test_recovers_a_known_thrust(monkeypatch):
    """Fly a made-up rocket straight up at 80% thrust, then solve for it."""
    t, v, h, mass = 0.0, 0.0, 0.0, 5.0e6
    dt, rows = 0.01, []
    for i in range(int(m.END / dt) + 1):
        if i % 100 == 0:
            rows.append((t, v, h / 1000))
        p, rho = m.atmosphere(min(h, 47e3))
        force = 0.8 * m.ENGINES * (m.THRUST + (m.P0 - p) * m.A_EXIT)
        a = (force - 0.5 * rho * v**2 * 0.3 * m.A_BODY) / mass - m.G0
        v, h, t = v + a * dt, h + v * dt, t + dt
        mass -= 0.8 * m.ENGINES * m.MDOT * dt
    t_d, v_d, h_d = np.array(rows).T
    monkeypatch.setattr(m, "t_d", t_d)
    monkeypatch.setattr(m, "v_d", v_d)
    monkeypatch.setattr(m, "flight_path", lambda: (np.minimum(h_d * 1000, 47e3), np.full(m.END + 1, np.pi / 2)))
    share = m.thrust_history()[10:100, 1]
    assert share == pytest.approx(0.8, abs=0.02)
