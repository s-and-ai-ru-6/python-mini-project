# Projectile Motion Calculator

Interactive CLI and Matplotlib trajectory animation tool computing Time of Flight (TOF), Maximum Height (`Hmax`), and Horizontal Range under `GRAVITY = 9.81` m/s².

## Run

```bash
python math/Projectile-Motion-Game/Projectile-Motion-Game.py
```

## Worked Example

For launch speed `20` m/s and launch angle `45`° (`angle_rad = π / 4`):

- `TOF = (2 * 20 * sin(π/4)) / 9.81 ≈ 2.88 s`
- `Hmax = (20² * sin²(π/4)) / (2 * 9.81) ≈ 10.19 m`
- `Range = (20² * sin(π/2)) / 9.81 ≈ 40.77 m`

You can execute the worked example in `main.__doc__` headlessly with:

```bash
MPLBACKEND=Agg pytest tests/test_projectile_motion.py -v
```
