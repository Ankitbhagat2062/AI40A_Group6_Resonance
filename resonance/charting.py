"""Server-side SVG charts so the browser receives finished markup, not a data payload."""


def _scale(values: list[float], out_min: float, out_max: float) -> list[float]:
    if not values:
        return []
    lo, hi = min(values), max(values)
    span = hi - lo or 1.0
    return [out_min + (v - lo) / span * (out_max - out_min) for v in values]


def weight_chart_svg(
    ages: list[float],
    weights: list[float],
    fit_ages: list[float] | None = None,
    fit_weights: list[float] | None = None,
    width: int = 720,
    height: int = 320,
) -> str:
    pad_l, pad_r, pad_t, pad_b = 52, 18, 18, 42
    inner_w = width - pad_l - pad_r
    inner_h = height - pad_t - pad_b

    if len(ages) < 2:
        return (
            f'<svg viewBox="0 0 {width} {height}" class="w-full h-auto" role="img">'
            f'<rect width="{width}" height="{height}" rx="16" fill="#f4efe6"/>'
            f'<text x="{width/2}" y="{height/2}" text-anchor="middle" '
            f'fill="#5c5346" font-size="14" font-family="Source Sans 3, sans-serif">'
            "Two or more weigh-ins will draw a trajectory here."
            "</text></svg>"
        )

    all_x = list(ages) + list(fit_ages or [])
    all_y = list(weights) + list(fit_weights or [])
    xs = _scale(ages, pad_l, pad_l + inner_w)
    ys = _scale(weights, pad_t + inner_h, pad_t)

    def poly(xv: list[float], yv: list[float]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xv, yv))

    fit_path = ""
    if fit_ages and fit_weights and len(fit_ages) >= 2:
        fxs = _scale(fit_ages, pad_l, pad_l + inner_w)
        # Map fit weights onto the same y domain as observed weights
        lo_y, hi_y = min(all_y), max(all_y)
        span_y = hi_y - lo_y or 1.0
        fys = [
            pad_t + inner_h - (v - lo_y) / span_y * inner_h for v in fit_weights
        ]
        # Re-scale observed points onto the combined y domain as well
        ys = [
            pad_t + inner_h - (v - lo_y) / span_y * inner_h for v in weights
        ]
        lo_x, hi_x = min(all_x), max(all_x)
        span_x = hi_x - lo_x or 1.0
        xs = [pad_l + (v - lo_x) / span_x * inner_w for v in ages]
        fxs = [pad_l + (v - lo_x) / span_x * inner_w for v in fit_ages]
        fit_path = (
            f'<polyline fill="none" stroke="#c45c26" stroke-width="2.5" '
            f'stroke-dasharray="6 4" points="{poly(fxs, fys)}" />'
        )

    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#1c3d2e" />'
        for x, y in zip(xs, ys)
    )
    y_min, y_max = min(all_y), max(all_y)
    x_min, x_max = min(all_x), max(all_x)

    return f"""
<svg viewBox="0 0 {width} {height}" class="w-full h-auto" role="img"
     aria-label="Weight over age chart">
  <rect width="{width}" height="{height}" rx="16" fill="#fbf8f2"/>
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + inner_h}"
        stroke="#cbbba6" stroke-width="1"/>
  <line x1="{pad_l}" y1="{pad_t + inner_h}" x2="{pad_l + inner_w}" y2="{pad_t + inner_h}"
        stroke="#cbbba6" stroke-width="1"/>
  <text x="12" y="{pad_t + 8}" fill="#5c5346" font-size="11"
        font-family="Source Sans 3, sans-serif">{y_max:.1f} kg</text>
  <text x="12" y="{pad_t + inner_h}" fill="#5c5346" font-size="11"
        font-family="Source Sans 3, sans-serif">{y_min:.1f} kg</text>
  <text x="{pad_l}" y="{height - 12}" fill="#5c5346" font-size="11"
        font-family="Source Sans 3, sans-serif">{x_min:.1f} yr</text>
  <text x="{width - pad_r - 48}" y="{height - 12}" fill="#5c5346" font-size="11"
        font-family="Source Sans 3, sans-serif">{x_max:.1f} yr</text>
  {fit_path}
  <polyline fill="none" stroke="#2a6f97" stroke-width="2.2"
            points="{poly(xs, ys)}" />
  {dots}
</svg>
""".strip()
