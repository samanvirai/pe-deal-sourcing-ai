from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Banker, Interaction, Signal


@dataclass
class BankerRecommendation:
    banker: Banker
    last_interaction_at: Optional[datetime]
    recent_signals: Sequence[Signal]
    outreach_draft: str
    reason: str


def _build_outreach_draft(banker: Banker, last_interaction_at: Optional[datetime], signals: Sequence[Signal]) -> str:
    name = f"{banker.first_name} {banker.last_name}"
    firm = banker.firm or "your team"
    greeting = f"Hi {banker.first_name}," if banker.first_name else "Hi there,"

    if signals:
        latest_signal = sorted(signals, key=lambda s: s.occurred_at or s.created_at)[-1]
        signal_phrase = latest_signal.title
        signal_context = latest_signal.description or ""
        body = (
            f"I saw the recent {signal_phrase} and thought it could be a good moment to reconnect with you and the team at {firm}. "
            f"{signal_context} "
            "We'd love to stay close to what you're seeing in the market and share how we're thinking about new opportunities."
        )
    else:
        body = (
            f"It's been a little while since we last connected and I wanted to reach out to see what you're seeing in the market at {firm}. "
            "We're actively looking at new deal flow and would welcome anything you think could be a fit."
        )

    timing_line = ""
    if last_interaction_at:
        months_ago = max(
            1,
            int((datetime.utcnow() - last_interaction_at).days / 30),
        )
        timing_line = f" It looks like we last spoke around {months_ago} month(s) ago, so this felt like a good time to check in."

    closing = "If you have a few minutes over the next couple of weeks, we’d welcome a quick call or an email with anything that might be relevant."

    return "\n\n".join(
        [
            greeting,
            body + timing_line,
            closing,
            "Best regards,\n[Your Name]",
        ]
    )


def _build_reason(last_interaction_at: Optional[datetime], signals: Sequence[Signal]) -> str:
    parts: list[str] = []
    if last_interaction_at:
        days_ago = (datetime.utcnow() - last_interaction_at).days
        parts.append(f"no interaction in ~{days_ago} days")
    else:
        parts.append("no prior logged interactions")

    if signals:
        parts.append(f"{len(signals)} recent signal(s)")

    return ", ".join(parts)


def get_recommended_bankers(db: Session, limit: int = 20, max_recent_days: int = 90) -> list[BankerRecommendation]:
    last_interaction_subq = (
        select(
            Interaction.banker_id,
            func.max(Interaction.occurred_at).label("last_interaction_at"),
        )
        .group_by(Interaction.banker_id)
        .subquery()
    )

    bankers_stmt = (
        select(Banker, last_interaction_subq.c.last_interaction_at)
        .select_from(Banker)
        .join(last_interaction_subq, Banker.id == last_interaction_subq.c.banker_id, isouter=True)
        .order_by(last_interaction_subq.c.last_interaction_at.asc().nullsfirst(), Banker.created_at.asc())
        .limit(limit)
    )

    results = db.execute(bankers_stmt).all()
    if not results:
        return []

    banker_ids = [row[0].id for row in results]
    cutoff = datetime.utcnow() - timedelta(days=max_recent_days)

    signals_stmt = (
        select(Signal)
        .where(Signal.banker_id.in_(banker_ids), Signal.occurred_at >= cutoff)
    )
    signals_by_banker: dict[int, list[Signal]] = {bid: [] for bid in banker_ids}
    for signal in db.scalars(signals_stmt).all():
        signals_by_banker.setdefault(signal.banker_id, []).append(signal)

    recommendations: list[BankerRecommendation] = []
    for banker, last_interaction_at in results:
        banker_signals = signals_by_banker.get(banker.id, [])
        outreach_draft = _build_outreach_draft(banker, last_interaction_at, banker_signals)
        reason = _build_reason(last_interaction_at, banker_signals)
        recommendations.append(
            BankerRecommendation(
                banker=banker,
                last_interaction_at=last_interaction_at,
                recent_signals=banker_signals,
                outreach_draft=outreach_draft,
                reason=reason,
            )
        )

    return recommendations

