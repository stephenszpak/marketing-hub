from __future__ import annotations

from sqlalchemy import Column, Integer, Float, Text, String
from .db import Base


class AaSessionsDaily(Base):
    __tablename__ = "aa_sessions_daily"

    # Composite primary key across date, channel, region (no surrogate id specified)
    date = Column(Text, primary_key=True)
    channel = Column(Text, primary_key=True)
    region = Column(Text, primary_key=True)
    visits = Column(Integer, nullable=False)
    pageviews = Column(Integer, nullable=False)
    ctr = Column(Float, nullable=True)
    conversions = Column(Integer, nullable=True)


class AssetsIndex(Base):
    __tablename__ = "assets_index"

    id = Column(Text, primary_key=True)
    title = Column(Text, nullable=False)
    type = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)
    persona = Column(Text, nullable=True)
    source = Column(Text, nullable=True)
    path = Column(Text, nullable=True)


class CompetitorPosts(Base):
    __tablename__ = "competitor_posts"

    id = Column(Text, primary_key=True)
    date = Column(Text, nullable=True)
    company = Column(Text, nullable=True)
    source = Column(Text, nullable=True)
    topic = Column(Text, nullable=True)
    text = Column(Text, nullable=True)
    url = Column(Text, nullable=True)


class PbiCatalog(Base):
    __tablename__ = "pbi_catalog"

    report_key = Column(Text, primary_key=True)
    reportId = Column(Text, nullable=True)
    groupId = Column(Text, nullable=True)
    embedUrl = Column(Text, nullable=True)


class Alerts(Base):
    __tablename__ = "alerts"

    id = Column(Text, primary_key=True)
    date = Column(Text, nullable=True)
    kpi = Column(Text, nullable=True)
    segment = Column(Text, nullable=True)
    delta_pct = Column(Float, nullable=True)
    message = Column(Text, nullable=True)
    severity = Column(Text, nullable=True)


class Personas(Base):
    __tablename__ = "personas"

    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    age_range = Column(Text, nullable=True)
    region = Column(Text, nullable=True)
    description = Column(Text, nullable=True)

