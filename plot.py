"""Draw figures/thrust.png."""
import matplotlib.pyplot as plt

from thrust_from_video import thrust_history, thrust_range

base, spread = thrust_history(), thrust_range()
t, use = base[:, 0], base[:, 0] >= 14  # the video data starts at 14 s

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.fill_between(t[use], 100 * spread.min(0)[use], 100 * spread.max(0)[use],
                alpha=0.3, label="range for other masses and drag")
ax.plot(t[use], 100 * base[use, 1], lw=2, label="best estimate")
ax.axhline(0, color="gray", lw=0.8)
ax.set(xlabel="Time [s]", ylabel="Thrust along the flight path\n[% of 28 engines]", xlim=(14, 185))
ax.legend()
fig.tight_layout()
fig.savefig("figures/thrust.png", dpi=160)
