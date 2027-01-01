"""How much thrust did Starship's first flight really have?

Newton's second law along the flight path, solved for thrust:
    F = m (dv/dt + g sin(gamma)) + drag

Speed and altitude come from the launch livestream (livestream.csv). Everything is SI and every angle is in radians.

Assumptions
- 28 engines count as full thrust.
- Raptor 2: 230 t of thrust at sea level, specific impulse 327 s (public figures).
  With a 1.3 m nozzle exit this gives 347 s in vacuum, matching the published value.
- Lift-off mass 5,000 t. Drag coefficient 0.3, a typical value for a slender rocket.
- F is thrust ALONG the flight path. Once the rocket tumbles (about 150 s), engines
  can still burn while pushing sideways, so zero here does not mean they were off.
- Altitude is shown in whole kilometers, so it is smoothed before use.
"""
from pathlib import Path

import numpy as np

P0, G0, RE, R_AIR = 101325.0, 9.80665, 6.371e6, 287.05
ENGINES = 28
THRUST = 230e3 * G0                 # per engine at sea level [N]
MDOT = THRUST / (327 * G0)          # per engine [kg/s]
A_EXIT = np.pi / 4 * 1.3**2         # nozzle exit [m^2]
A_BODY = np.pi / 4 * 9.0**2         # rocket cross-section [m^2]
END = 185                           # last second analyzed

t_d, v_d, h_d = np.loadtxt(Path(__file__).with_name("livestream.csv"), delimiter=",", skiprows=1).T
h_d = h_d * 1000


def atmosphere(h):
    """Standard atmosphere up to 47 km: pressure [Pa] and density [kg/m^3]."""
    T, p, base = 288.15, P0, 0.0
    for top, lapse in ((11e3, -6.5e-3), (20e3, 0), (32e3, 1e-3), (47e3, 2.8e-3)):
        dh = min(h, top) - base
        T2 = T + lapse * dh
        p *= np.exp(-G0 * dh / (R_AIR * T)) if lapse == 0 else (T2 / T) ** (-G0 / (R_AIR * lapse))
        T, base = T2, top
        if h <= top:
            break
    return p, p / (R_AIR * T)


def flight_path():
    """Smooth altitude and climb angle for each second, from the video."""
    use, k = t_d <= END, np.arange(2, 6)
    # +500 m: the display cuts altitude down to whole kilometers
    c = np.linalg.lstsq((t_d[use, None] / END) ** k, h_d[use] + 500 * (h_d[use] > 0), rcond=None)[0]
    t = np.arange(END + 1.0)
    h = (t[:, None] / END) ** k @ c
    climb = (k * (t[:, None] / END) ** (k - 1)) @ c / END
    gamma = np.arcsin(np.clip(climb / np.interp(t, t_d, v_d), -1, 1))
    gamma[t < 30] = np.pi / 2       # altitude still reads zero: straight up
    return h, gamma


def speed(t, half_window=8):
    """Speed and acceleration from a local quadratic fit."""
    t = max(t, t_d[0])
    near = abs(t_d - t) <= half_window
    c = np.polyfit(t_d[near] - t, v_d[near], 2)
    return c[2], c[1]


def thrust_history(mass=5.0e6, cd=0.3):
    """Rows of time [s], thrust as a share of 28 engines, thrust [N], mass [kg]."""
    h, gamma = flight_path()
    rows = []
    for t in range(END + 1):
        v, a = speed(t)
        p, rho = atmosphere(h[t])
        drag = 0.5 * rho * v**2 * cd * A_BODY
        force = mass * (a + G0 * np.sin(gamma[t])) + drag
        share = force / (ENGINES * (THRUST + (P0 - p) * A_EXIT))
        rows.append((t, share, force, mass))
        mass -= max(share, 0) * ENGINES * MDOT
    return np.array(rows)


def thrust_range():
    """Thrust share for lighter and heavier rockets with half and double the drag."""
    return np.array([thrust_history(m, cd)[:, 1] for m in (4.8e6, 5.2e6) for cd in (0.15, 0.6)])


if __name__ == "__main__":
    base, spread = thrust_history(), thrust_range()
    print("time  share  range")
    for t in (20, 40, 60, 85, 100, 120, 140, 150, 160, 170):
        print(f"{t:4d}  {base[t,1]:5.0%}  {spread[:,t].min():.0%} to {spread[:,t].max():.0%}")
