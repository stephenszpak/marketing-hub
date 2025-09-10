from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import SessionLocal, Base
from ..models import AaSessionsDaily


@dataclass
class ParsedRequest:
    rsid: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    dimension: str
    metric_ids: List[str]
    limit: int
    page: int


def _parse_date(date_str: str) -> str:
    # Accept either YYYY-MM-DD or full ISO with time; normalize to YYYY-MM-DD
    if "T" in date_str:
        return date_str.split("T")[0]
    return date_str


def _parse_request(req: Dict[str, Any]) -> ParsedRequest:
    if not isinstance(req, dict):
        raise ValueError("Request must be an object")

    rsid = req.get("rsid")
    if not rsid:
        raise ValueError("Missing rsid")

    # globalFilters[0].dateRange expected as "<start>/<end>"
    gf = req.get("globalFilters") or []
    if not gf or not isinstance(gf, list) or not gf[0].get("dateRange"):
        raise ValueError("Missing globalFilters[0].dateRange")
    dr = gf[0]["dateRange"]
    if not isinstance(dr, str) or "/" not in dr:
        raise ValueError("dateRange must be '<start>/<end>'")
    start_raw, end_raw = dr.split("/", 1)
    start_date = _parse_date(start_raw)
    end_date = _parse_date(end_raw)

    metric_container = req.get("metricContainer") or {}
    metrics = metric_container.get("metrics") or []
    if not metrics or not isinstance(metrics, list):
        raise ValueError("metricContainer.metrics is required")
    metric_ids = []
    for m in metrics:
        mid = m.get("id") if isinstance(m, dict) else None
        if not mid:
            raise ValueError("Each metric must have an id")
        metric_ids.append(mid)

    dimension = req.get("dimension")
    if not dimension:
        raise ValueError("Missing dimension")

    settings = req.get("settings") or {}
    limit = int(settings.get("limit") or 50)
    page = int(settings.get("page") or 0)
    if limit <= 0:
        limit = 50
    if page < 0:
        page = 0

    return ParsedRequest(
        rsid=rsid,
        start_date=start_date,
        end_date=end_date,
        dimension=dimension,
        metric_ids=metric_ids,
        limit=limit,
        page=page,
    )


def _metric_expr(metric_id: str):
    mid = metric_id.lower()
    if mid in ("metrics/visits", "visits"):
        return func.sum(AaSessionsDaily.visits)
    if mid in ("metrics/pageviews", "pageviews"):
        return func.sum(AaSessionsDaily.pageviews)
    if mid in ("metrics/click-through-rate", "metrics/ctr", "ctr"):
        # weighted CTR = sum(ctr * visits)/nullif(sum(visits),0)
        return func.coalesce(
            func.sum(func.coalesce(AaSessionsDaily.ctr, 0) * func.coalesce(AaSessionsDaily.visits, 0))
            / func.nullif(func.sum(func.coalesce(AaSessionsDaily.visits, 0)), 0),
            0.0,
        )
    if mid in ("metrics/instances", "instances"):
        return func.count(1)
    raise ValueError(f"Unsupported metric: {metric_id}")


def _group_column_for_dimension(dimension: str):
    dim = dimension.lower()
    if dim in ("variables/marketingchannel", "marketingchannel", "channel"):
        return AaSessionsDaily.channel
    raise ValueError(f"Unsupported dimension: {dimension}")


def run_report(req_json: Dict[str, Any], db: Optional[Session] = None) -> Dict[str, Any]:
    parsed = _parse_request(req_json)

    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True
    try:
        # Ensure tables exist (no-op if already created)
        try:
            bind = db.get_bind()
            Base.metadata.create_all(bind=bind)
        except Exception:
            # Ignore create errors in read path
            pass
        group_col = _group_column_for_dimension(parsed.dimension)
        metric_exprs = [_metric_expr(m) for m in parsed.metric_ids]

        # Base query: filter dates inclusive
        q = (
            select(
                group_col.label("group_value"),
                *[expr.label(f"m{i}") for i, expr in enumerate(metric_exprs)],
            )
            .where(AaSessionsDaily.date >= parsed.start_date)
            .where(AaSessionsDaily.date <= parsed.end_date)
            .group_by(group_col)
        )

        rows = db.execute(q).all()

        # Sort by first metric descending if numeric
        def _sort_key(r):
            # r is Row(group_value, m0, m1, ...)
            return (r[1] or 0)

        rows_sorted = sorted(rows, key=_sort_key, reverse=True)

        total_elements = len(rows_sorted)
        start_index = parsed.page * parsed.limit
        end_index = start_index + parsed.limit
        page_rows = rows_sorted[start_index:end_index]

        # Build response rows
        data_rows: List[Dict[str, Any]] = []
        for r in page_rows:
            group_value = r[0]
            metrics_values = [float(r[i + 1]) if r[i + 1] is not None else 0.0 for i in range(len(metric_exprs))]
            # visits and pageviews should be integers
            out_values: List[Any] = []
            for mid, v in zip(parsed.metric_ids, metrics_values):
                mid_l = mid.lower()
                if mid_l in ("metrics/visits", "visits", "metrics/pageviews", "pageviews", "metrics/instances", "instances"):
                    out_values.append(int(round(v)))
                else:
                    out_values.append(float(v))

            data_rows.append(
                {
                    "itemId": f"c:{group_value}",
                    "value": group_value,
                    "data": out_values,
                }
            )

        # Summary totals across entire filtered set
        totals: List[Any] = []
        for mid in parsed.metric_ids:
            mid_l = mid.lower()
            if mid_l in ("metrics/visits", "visits"):
                tot = db.execute(
                    select(func.sum(AaSessionsDaily.visits)).where(
                        AaSessionsDaily.date >= parsed.start_date,
                        AaSessionsDaily.date <= parsed.end_date,
                    )
                ).scalar() or 0
                totals.append(int(tot))
            elif mid_l in ("metrics/pageviews", "pageviews"):
                tot = db.execute(
                    select(func.sum(AaSessionsDaily.pageviews)).where(
                        AaSessionsDaily.date >= parsed.start_date,
                        AaSessionsDaily.date <= parsed.end_date,
                    )
                ).scalar() or 0
                totals.append(int(tot))
            elif mid_l in ("metrics/click-through-rate", "metrics/ctr", "ctr"):
                num = db.execute(
                    select(func.sum(func.coalesce(AaSessionsDaily.ctr, 0) * func.coalesce(AaSessionsDaily.visits, 0))).where(
                        AaSessionsDaily.date >= parsed.start_date,
                        AaSessionsDaily.date <= parsed.end_date,
                    )
                ).scalar() or 0.0
                den = db.execute(
                    select(func.sum(func.coalesce(AaSessionsDaily.visits, 0))).where(
                        AaSessionsDaily.date >= parsed.start_date,
                        AaSessionsDaily.date <= parsed.end_date,
                    )
                ).scalar() or 0
                totals.append(float(num) / float(den) if den else 0.0)
            elif mid_l in ("metrics/instances", "instances"):
                cnt = db.execute(
                    select(func.count()).select_from(AaSessionsDaily).where(
                        AaSessionsDaily.date >= parsed.start_date,
                        AaSessionsDaily.date <= parsed.end_date,
                    )
                ).scalar() or 0
                totals.append(int(cnt))
            else:
                raise ValueError(f"Unsupported metric: {mid}")

        total_pages = (total_elements + parsed.limit - 1) // parsed.limit if parsed.limit else 1
        current_page = parsed.page
        first_page = current_page <= 0
        last_page = (current_page + 1) >= max(total_pages, 1)
        number_of_elements = len(page_rows)

        result = {
            "totalPages": max(total_pages, 1),
            "firstPage": first_page,
            "lastPage": last_page,
            "numberOfElements": number_of_elements,
            "columns": {
                "dimension": {"id": parsed.dimension, "type": "string"},
                "columnIds": [str(i) for i in range(len(parsed.metric_ids))],
            },
            "rows": data_rows,
            "summaryData": {"totals": totals},
        }

        return result
    finally:
        if close_db and db is not None:
            db.close()
