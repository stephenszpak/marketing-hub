#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
from pathlib import Path
from datetime import date, timedelta
from random import Random
from typing import Iterable


def _ensure_deps_or_reexec():
    try:
        import sqlalchemy  # noqa: F401
    except Exception:
        # Try to re-exec under the repo's virtualenv if available
        venv_py = Path("apps/api/.venv/bin/python")
        if venv_py.exists() and os.access(venv_py, os.X_OK):
            os.execv(str(venv_py), [str(venv_py), __file__])
        sys.stderr.write(
            "Missing Python deps (e.g., sqlalchemy).\n"
            "Run 'pnpm install' or 'bash scripts/install_api.sh',\n"
            "or execute with 'apps/api/.venv/bin/python scripts/seed.py'.\n"
        )
        raise


_ensure_deps_or_reexec()

from sqlalchemy import select

# Reuse the API's DB engine, session, and models
from apps.api.db import Base, engine, SessionLocal
from apps.api import models as m


def chunked(iterable: Iterable, size: int):
    buf = []
    for item in iterable:
        buf.append(item)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


def seed():
    rng = Random(42)

    # Create tables if needed
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        today = date.today()

        # 1) aa_sessions_daily — last 60 days across channels and regions
        channels = [
            "Paid Social",
            "LinkedIn Ads",
            "Email",
            "Organic",
            "Direct",
        ]
        regions = ["NA", "EU", "APAC"]

        if not db.execute(select(m.AaSessionsDaily).limit(1)).first():
            rows = []
            for i in range(60):
                d = (today - timedelta(days=i)).isoformat()
                for ch in channels:
                    for rg in regions:
                        base = 80 + (hash(ch + rg) % 70)  # channel/region baseline
                        visits = base + rng.randint(-15, 25)
                        visits = max(10, visits)
                        pageviews = int(visits * (1.8 + rng.random() * 0.8))
                        ctr = round(0.05 + rng.random() * 0.15, 4)
                        conversions = int(visits * ctr * (0.2 + rng.random() * 0.6))
                        rows.append(
                            m.AaSessionsDaily(
                                date=d,
                                channel=ch,
                                region=rg,
                                visits=visits,
                                pageviews=pageviews,
                                ctr=ctr,
                                conversions=conversions,
                            )
                        )
            # Insert in chunks for efficiency
            for batch in chunked(rows, 1000):
                db.add_all(batch)

        # 2) assets_index — sample assets
        if not db.execute(select(m.AssetsIndex).limit(1)).first():
            db.add_all(
                [
                    m.AssetsIndex(
                        id="asset_guides_getting_started",
                        title="Getting Started Guide",
                        type="pdf",
                        tags="guide,intro,onboarding",
                        persona="Beginner",
                        source="internal",
                        path="/assets/guides/getting-started.pdf",
                    ),
                    m.AssetsIndex(
                        id="asset_blog_growth_engines",
                        title="Five Growth Engines for 2025",
                        type="article",
                        tags="growth,marketing,strategy",
                        persona="Professional",
                        source="blog",
                        path="https://example.com/blog/growth-engines-2025",
                    ),
                    m.AssetsIndex(
                        id="asset_webinar_ab_testing",
                        title="A/B Testing 101",
                        type="webinar",
                        tags="experimentation,ab-testing",
                        persona="Analyst",
                        source="webinar",
                        path="https://example.com/webinars/ab-testing-101",
                    ),
                ]
            )

        # 3) competitor_posts — sample items
        if not db.execute(select(m.CompetitorPosts).limit(1)).first():
            db.add_all(
                [
                    m.CompetitorPosts(
                        id="cmp_post_001",
                        date=today.isoformat(),
                        company="AcmeCo",
                        source="twitter",
                        topic="feature-launch",
                        text="Launching AcmeCo Insights — AI-powered dashboards for marketers.",
                        url="https://twitter.com/acmeco/status/1",
                    ),
                    m.CompetitorPosts(
                        id="cmp_post_002",
                        date=(today - timedelta(days=2)).isoformat(),
                        company="Globex",
                        source="blog",
                        topic="benchmarking",
                        text="New industry benchmark report reveals rising CTR across paid social.",
                        url="https://blog.globex.com/posts/benchmark-report",
                    ),
                    m.CompetitorPosts(
                        id="cmp_post_003",
                        date=(today - timedelta(days=7)).isoformat(),
                        company="Initech",
                        source="linkedin",
                        topic="case-study",
                        text="How we lifted conversions by 22% with funnel optimization.",
                        url="https://linkedin.com/posts/initech/case-study-123",
                    ),
                ]
            )

        # 4) personas — a few examples
        if not db.execute(select(m.Personas).limit(1)).first():
            db.add_all(
                [
                    m.Personas(
                        id="persona_beginner",
                        name="Beginner",
                        age_range="18-24",
                        region="NA",
                        description="New to the product and exploring onboarding content.",
                    ),
                    m.Personas(
                        id="persona_professional",
                        name="Professional",
                        age_range="25-40",
                        region="EU",
                        description="Experienced user seeking advanced best practices.",
                    ),
                    m.Personas(
                        id="persona_analyst",
                        name="Analyst",
                        age_range="25-40",
                        region="APAC",
                        description="Data-driven persona focused on analytics and insights.",
                    ),
                ]
            )

        # 5) pbi_catalog — dummy report keys
        if not db.execute(select(m.PbiCatalog).limit(1)).first():
            db.add_all(
                [
                    m.PbiCatalog(
                        report_key="sales_overview",
                        reportId="rpt-0001",
                        groupId="grp-000",
                        embedUrl="https://app.powerbi.com/reportEmbed?reportId=rpt-0001",
                    ),
                    m.PbiCatalog(
                        report_key="marketing_funnel",
                        reportId="rpt-0002",
                        groupId="grp-000",
                        embedUrl="https://app.powerbi.com/reportEmbed?reportId=rpt-0002",
                    ),
                    m.PbiCatalog(
                        report_key="regional_performance",
                        reportId="rpt-0003",
                        groupId="grp-000",
                        embedUrl="https://app.powerbi.com/reportEmbed?reportId=rpt-0003",
                    ),
                ]
            )

        db.commit()
        print("Seed completed.")


if __name__ == "__main__":
    seed()
