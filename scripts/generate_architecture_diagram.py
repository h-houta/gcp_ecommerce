#!/usr/bin/env python3
"""Generate architecture diagram for Ecommerce GCP Pipeline:
- White background, dashed module borders, clear fill
- Real GCP service icons
- Left-to-right data flow
- Clean grid layout
"""

from diagrams import Cluster, Diagram, Edge
from diagrams.gcp.analytics import BigQuery, Composer, DataCatalog, Dataflow, Pubsub
from diagrams.gcp.compute import Functions
from diagrams.gcp.operations import Monitoring
from diagrams.gcp.security import Iam
from diagrams.gcp.storage import Storage as GCS
from diagrams.onprem.iac import Terraform

OUT = "/home/houta/Projects/gcp_ecommerce/upwork_media/00_architecture_diagram"

# ── Reference-matching styles ────────────────────────────────────────────────
MODULE = {
    "style": "dashed",
    "bgcolor": "transparent",
    "color": "#64748B",
    "penwidth": "1.5",
    "fontsize": "13",
    "fontcolor": "#1E293B",
    "fontname": "Helvetica-Bold",
    "labeljust": "l",
    "margin": "24",
}

THIN = {"color": "#94A3B8", "penwidth": "1.5"}
LABEL = {"fontsize": "9", "fontcolor": "#64748B", "fontname": "Helvetica"}

with Diagram(
    "",
    filename=OUT,
    show=False,
    direction="LR",
    outformat="png",
    graph_attr={
        "bgcolor": "white",
        "pad": "1.0",
        "ranksep": "1.4",
        "nodesep": "0.9",
        "fontname": "Helvetica-Bold",
        "fontsize": "22",
        "fontcolor": "#0F172A",
        "label": "GCP Data Engineering Pipeline\nEnd-to-End E-Commerce Order Processing\n ",
        "labelloc": "t",
        "dpi": "200",
        "size": "24,14!",
        "ratio": "compress",
    },
    node_attr={
        "fontname": "Helvetica",
        "fontsize": "10",
        "fontcolor": "#334155",
    },
):

    # ── Row 1: Main data flow (L → R) ───────────────────────────────────

    with Cluster("Module 1: Data Ingestion", graph_attr=MODULE):
        gcs_raw = GCS("GCS Raw Zone")
        trigger = Functions("Cloud Function\nTrigger")

    with Cluster("Module 2: Data Processing", graph_attr=MODULE):
        catalog = DataCatalog("Data Catalog")
        etl = Dataflow("Dataflow ETL\n(Apache Beam)")
        gcs_cur = GCS("GCS Curated\n(Parquet)")

    with Cluster("Module 3: Data Warehouse", graph_attr=MODULE):
        bq = BigQuery("BigQuery\n(Star Schema)")

    with Cluster("Module 4: Analytics & BI", graph_attr=MODULE):
        looker = BigQuery("Looker Studio\nDashboard")

    # ── Row 2: Supporting services ───────────────────────────────────────

    with Cluster("Workflow Orchestration", graph_attr=MODULE):
        composer = Composer("Cloud Composer\n(Managed Airflow)")
        pubsub = Pubsub("Pub/Sub Alerts")

    with Cluster("Security & Governance", graph_attr=MODULE):
        iam = Iam("IAM Service\nAccounts")

    with Cluster("Infrastructure", graph_attr=MODULE):
        tf = Terraform("Terraform IaC")
        mon = Monitoring("Cloud\nMonitoring")

    # ── Main data flow edges (solid, L → R) ──────────────────────────────
    gcs_raw >> Edge(label="event", **LABEL, **THIN) >> trigger
    trigger >> Edge(label="starts", **LABEL, **THIN) >> etl
    etl >> Edge(label="discover", **LABEL, **THIN) >> catalog
    etl >> Edge(label="write", **LABEL, **THIN) >> gcs_cur
    gcs_cur >> Edge(label="external\ntable", **LABEL, **THIN) >> bq
    etl >> Edge(label="load", **LABEL, **THIN) >> bq
    bq >> Edge(**THIN) >> looker

    # ── Supporting edges (dashed) ────────────────────────────────────────
    composer >> Edge(style="dashed", label="orchestrates", **LABEL, **THIN) >> etl
    composer >> Edge(style="dashed", **THIN) >> pubsub
    iam >> Edge(style="dashed", label="governs", **LABEL, **THIN) >> bq
    tf >> Edge(style="dashed", **THIN) >> gcs_raw
    mon >> Edge(style="dashed", **THIN) >> pubsub

print(f"Saved: {OUT}.png")
