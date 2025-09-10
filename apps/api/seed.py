from __future__ import annotations

import sys
import argparse
from datetime import date, timedelta

from sqlalchemy import select

from .db import Base, engine, SessionLocal
from . import models as m


def seed(reset: bool = False):
    # Create tables if they do not exist
    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        today = date.today()
        # Seed aa_sessions_daily
        if not db.execute(select(m.AaSessionsDaily).limit(1)).first():
            rows = [
                m.AaSessionsDaily(
                    date=(today - timedelta(days=i)).isoformat(),
                    channel=ch,
                    region=rg,
                    visits=100 + i * 5,
                    pageviews=200 + i * 7,
                    ctr=0.12 + i * 0.001,
                    conversions=10 + i,
                )
                for i in range(3)
                for ch in ("email", "social")
                for rg in ("NA", "EU")
            ]
            db.add_all(rows)

        # Seed assets_index
        if not db.execute(select(m.AssetsIndex).limit(1)).first():
            db.add_all(
                [
                    m.AssetsIndex(
                        id="asset_001",
                        title="Welcome Guide",
                        type="pdf",
                        tags="getting-started,guide",
                        persona="beginner",
                        source="internal",
                        path="/assets/welcome.pdf",
                    ),
                    m.AssetsIndex(
                        id="asset_002",
                        title="Pro Tips",
                        type="article",
                        tags="tips,advanced",
                        persona="pro",
                        source="blog",
                        path="https://example.com/pro-tips",
                    ),
                ]
            )

        # Seed competitor_posts
        if not db.execute(select(m.CompetitorPosts).limit(1)).first():
            db.add_all(
                [
                    m.CompetitorPosts(
                        id="cmp_001",
                        date=today.isoformat(),
                        company="AcmeCo",
                        source="twitter",
                        topic="launch",
                        text="We launched a new feature!",
                        url="https://twitter.com/acmeco/status/1",
                    ),
                    m.CompetitorPosts(
                        id="cmp_002",
                        date=(today - timedelta(days=1)).isoformat(),
                        company="Globex",
                        source="blog",
                        topic="case-study",
                        text="How we improved performance",
                        url="https://blog.globex.com/case-study",
                    ),
                ]
            )

        # Seed pbi_catalog
        if not db.execute(select(m.PbiCatalog).limit(1)).first():
            db.add_all(
                [
                    m.PbiCatalog(
                        report_key="sales_overview",
                        reportId="rpt-123",
                        groupId="grp-1",
                        embedUrl="https://app.powerbi.com/reportEmbed?reportId=rpt-123",
                    ),
                    m.PbiCatalog(
                        report_key="marketing_funnel",
                        reportId="rpt-456",
                        groupId="grp-1",
                        embedUrl="https://app.powerbi.com/reportEmbed?reportId=rpt-456",
                    ),
                ]
            )

        # Seed alerts
        if not db.execute(select(m.Alerts).limit(1)).first():
            db.add_all(
                [
                    m.Alerts(
                        id="al_001",
                        date=today.isoformat(),
                        kpi="CTR",
                        segment="email",
                        delta_pct=-12.5,
                        message="CTR dropped vs yesterday",
                        severity="medium",
                    ),
                    m.Alerts(
                        id="al_002",
                        date=today.isoformat(),
                        kpi="Conversions",
                        segment="social",
                        delta_pct=8.2,
                        message="Conversions trending up",
                        severity="low",
                    ),
                ]
            )

        # Seed personas
        if not db.execute(select(m.Personas).limit(1)).first():
            db.add_all(
                [
                    m.Personas(
                        id="p1",
                        name="Beginner",
                        age_range="18-24",
                        region="NA",
                        description="New to our product",
                    ),
                    m.Personas(
                        id="p2",
                        name="Professional",
                        age_range="25-40",
                        region="EU",
                        description="Experienced power user",
                    ),
                ]
            )

        db.commit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the database with sample data")
    parser.add_argument("--reset", action="store_true", help="Drop all tables before seeding")
    args = parser.parse_args()

    try:
        seed(reset=args.reset)
        print("Seed completed.")
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        raise
