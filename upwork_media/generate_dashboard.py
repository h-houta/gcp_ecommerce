"""Generate Ecommerce pipeline dashboard as HTML + PNG screenshots."""

import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Load data ─────────────────────────────────────────────────────────────────

with open("/tmp/kpi.json") as f:
    kpi = json.load(f)[0]
with open("/tmp/monthly.json") as f:
    monthly = json.load(f)
with open("/tmp/categories.json") as f:
    categories = json.load(f)
with open("/tmp/regions.json") as f:
    regions = json.load(f)
with open("/tmp/vouchers.json") as f:
    vouchers = json.load(f)

ECOMMERCE_ORANGE = "#F68B1E"
DARK_BG = "#1a1a2e"
CARD_BG = "#16213e"
TEXT_COLOR = "#e0e0e0"
GRID_COLOR = "#2a2a4a"

# ── Dashboard ─────────────────────────────────────────────────────────────────

fig = make_subplots(
    rows=4,
    cols=2,
    subplot_titles=[
        "Monthly Order Volume & Revenue (Jan-May 2023)",
        "Top 10 Categories by Net Merchandise Value",
        "Orders by Region (Egyptian Governorates)",
        "Unique Customers by Region",
        "Top Voucher Campaigns by Usage",
        "",
    ],
    specs=[
        [{"colspan": 2}, None],
        [{}, {}],
        [{}, {}],
        [{"colspan": 2}, None],
    ],
    vertical_spacing=0.08,
    horizontal_spacing=0.08,
    row_heights=[0.3, 0.3, 0.3, 0.1],
)

# ── Row 1: Monthly trend (combo chart) ───────────────────────────────────────

months = [m["month"] for m in monthly]
order_counts = [int(m["order_count"]) for m in monthly]
nmv_usd = [float(m["total_nmv_usd"]) for m in monthly]

fig.add_trace(
    go.Bar(
        x=months,
        y=order_counts,
        name="Orders",
        marker_color=ECOMMERCE_ORANGE,
        opacity=0.8,
    ),
    row=1,
    col=1,
)
fig.add_trace(
    go.Scatter(
        x=months,
        y=nmv_usd,
        name="NMV (USD)",
        line=dict(color="#00d4aa", width=3),
        yaxis="y2",
    ),
    row=1,
    col=1,
)

# ── Row 2 Left: Top categories ───────────────────────────────────────────────

cat_names = [c["category"] for c in categories[:10]][::-1]
cat_nmv = [float(c["total_nmv_usd"]) for c in categories[:10]][::-1]

fig.add_trace(
    go.Bar(
        x=cat_nmv,
        y=cat_names,
        orientation="h",
        name="Category NMV",
        marker_color=ECOMMERCE_ORANGE,
        showlegend=False,
    ),
    row=2,
    col=2,
)

# ── Row 2 Right: Region orders ───────────────────────────────────────────────

reg_names = [r["Region"] for r in regions[:12]][::-1]
reg_orders = [int(r["order_count"]) for r in regions[:12]][::-1]

fig.add_trace(
    go.Bar(
        x=reg_orders,
        y=reg_names,
        orientation="h",
        name="Region Orders",
        marker_color="#4ecdc4",
        showlegend=False,
    ),
    row=2,
    col=1,
)

# ── Row 3 Left: Region customers ─────────────────────────────────────────────

reg_customers = [int(r["unique_customers"]) for r in regions[:12]][::-1]

fig.add_trace(
    go.Bar(
        x=reg_customers,
        y=reg_names,
        orientation="h",
        name="Customers",
        marker_color="#ff6b6b",
        showlegend=False,
    ),
    row=3,
    col=1,
)

# ── Row 3 Right: Voucher campaigns ───────────────────────────────────────────

vouch_names = [v["voucher_campaign"][:20] for v in vouchers[:10]][::-1]
vouch_usage = [int(v["usage_count"]) for v in vouchers[:10]][::-1]

fig.add_trace(
    go.Bar(
        x=vouch_usage,
        y=vouch_names,
        orientation="h",
        name="Voucher Usage",
        marker_color="#a29bfe",
        showlegend=False,
    ),
    row=3,
    col=2,
)

# ── KPI annotations ──────────────────────────────────────────────────────────

kpi_text = (
    f"<b>{int(kpi['total_orders']):,}</b> Orders  |  "
    f"<b>{int(kpi['total_customers']):,}</b> Customers  |  "
    f"<b>${float(kpi['total_nmv_usd']):,.0f}</b> NMV (USD)  |  "
    f"<b>{int(kpi['total_regions'])}</b> Regions  |  "
    f"<b>{int(kpi['total_categories'])}</b> Categories"
)

fig.add_annotation(
    text=kpi_text,
    xref="paper",
    yref="paper",
    x=0.5,
    y=1.06,
    showarrow=False,
    font=dict(size=14, color=TEXT_COLOR),
)

# ── Layout ────────────────────────────────────────────────────────────────────

fig.update_layout(
    title=dict(
        text="<b>Ecommerce Egypt E-Commerce Pipeline</b><br><sup>GCS → Dataflow (Apache Beam) → BigQuery | Orchestrated by Cloud Composer | Infrastructure: Terraform</sup>",
        x=0.5,
        font=dict(size=22, color="white"),
    ),
    height=1400,
    width=1400,
    paper_bgcolor=DARK_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR, size=11),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=-0.02,
        xanchor="center",
        x=0.5,
        bgcolor="rgba(0,0,0,0)",
    ),
    margin=dict(t=120, b=40, l=20, r=20),
)

# Style all axes
fig.update_xaxes(gridcolor=GRID_COLOR, zeroline=False)
fig.update_yaxes(gridcolor=GRID_COLOR, zeroline=False)

# Subtitle styling
for annotation in fig.layout.annotations:
    if hasattr(annotation, "font") and annotation.font is None:
        annotation.font = dict(color=TEXT_COLOR)
    if annotation.text in [s for s in fig.layout.annotations]:
        annotation.update(font=dict(size=13, color="#b0b0b0"))

OUT_DIR = "/home/houta/Projects/gcp_ecommerce/upwork_media"

# Save as interactive HTML
fig.write_html(f"{OUT_DIR}/dashboard.html", include_plotlyjs="cdn")
print(f"Saved: {OUT_DIR}/dashboard.html")

# Save as PNG
fig.write_image(f"{OUT_DIR}/looker_dashboard_full.png", scale=2)
print(f"Saved: {OUT_DIR}/looker_dashboard_full.png")

# ── Individual chart exports for portfolio ────────────────────────────────────

# Monthly trend standalone
fig_monthly = go.Figure()
fig_monthly.add_trace(
    go.Bar(x=months, y=order_counts, name="Orders", marker_color=ECOMMERCE_ORANGE)
)
fig_monthly.add_trace(
    go.Scatter(
        x=months, y=nmv_usd, name="NMV (USD)", line=dict(color="#00d4aa", width=3)
    )
)
fig_monthly.update_layout(
    title="Monthly Order Volume & Revenue (Jan-May 2023)",
    height=500,
    width=900,
    paper_bgcolor=DARK_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR),
    xaxis=dict(gridcolor=GRID_COLOR),
    yaxis=dict(gridcolor=GRID_COLOR),
)
fig_monthly.write_image(f"{OUT_DIR}/looker_monthly_chart.png", scale=2)
print(f"Saved: {OUT_DIR}/looker_monthly_chart.png")

# Regional breakdown standalone
fig_region = go.Figure()
fig_region.add_trace(
    go.Bar(
        x=[int(r["order_count"]) for r in regions[:15]][::-1],
        y=[r["Region"] for r in regions[:15]][::-1],
        orientation="h",
        marker_color="#4ecdc4",
    )
)
fig_region.update_layout(
    title="Orders by Egyptian Governorate",
    height=500,
    width=900,
    paper_bgcolor=DARK_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR),
    xaxis=dict(gridcolor=GRID_COLOR),
    yaxis=dict(gridcolor=GRID_COLOR),
)
fig_region.write_image(f"{OUT_DIR}/looker_regional_breakdown.png", scale=2)
print(f"Saved: {OUT_DIR}/looker_regional_breakdown.png")

print("\nDone! All dashboard images generated.")
