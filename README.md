# Starship 1 Launch Model

The first flight of the largest rocket ever built lasted four minutes. With only the speed and altitude shown on the livestream, can Newton's second law reveal when it started to fail?

![Thrust along the flight path against time](figures/thrust.png)

## Result

| Time | Thrust along the flight path, as a share of 28 engines | Range |
| --- | --- | --- |
| 20 s | 95% | 91% to 99% |
| 60 s | 67% | 64% to 70% |
| 85 s | 72% | 69% to 75% |
| 140 s | 51% | 49% to 53% |
| 160 s | 0% | 0% |

The range comes from changing the lift-off mass by 4% and halving or doubling the drag coefficient. It doesn't cover errors in the livestream data.

## How it works

Newton's second law along the flight path, solved for thrust:

```
F = m (dv/dt + g sin(gamma)) + drag
```

1. Speed and altitude are read from the livestream once per second (`livestream.csv`).
2. A local quadratic fit gives speed and acceleration. A smooth curve through the altitude gives the climb angle, because the video shows altitude only in whole kilometers.
3. A standard atmosphere gives the pressure and density for the drag and the engine thrust.
4. The rocket gets lighter each second by the propellant that the solved thrust needs.

## What it can't tell you

- It measures thrust **along the flight path**. Once the rocket tumbles, at about 150 s, engines can still burn while pushing sideways. Zero doesn't mean that they were off.
- Lower thrust isn't always a failure. Part of the drop before 85 s is planned throttling.
- Engine data, lift-off mass, and drag are public or typical values, listed at the top of `thrust_from_video.py`.

## Run it

```
pip install -r requirements.txt
python thrust_from_video.py   # prints the thrust history
python plot.py                # recreates the figure
pytest                        # runs the checks
```

## How it is checked

- The atmosphere matches the standard tables up to 32 km.
- The engine model gives the published vacuum specific impulse of about 347 s.
- Given a made-up rocket flying at 80% thrust, the solver recovers 80%.

## Credits

The speed and altitude were collected from the launch livestream for my original study of this flight. This version of the model was rewritten from scratch with the help of an AI agent.

Released under the [MIT License](LICENSE).
