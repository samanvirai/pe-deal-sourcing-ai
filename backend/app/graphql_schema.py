from __future__ import annotations

from datetime import datetime
from typing import List, Optional

import strawberry
from sqlalchemy.orm import Session

from .db import get_db
from .models import Banker as BankerModel, Interaction as InteractionModel, Signal as SignalModel
from .recommendations import BankerRecommendation, get_recommended_bankers


@strawberry.type
class Signal:
    id: int
    kind: str
    title: str
    description: Optional[str]
    source_url: Optional[str]
    occurred_at: datetime


@strawberry.type
class Interaction:
    id: int
    interaction_type: str
    subject: Optional[str]
    notes: Optional[str]
    occurred_at: datetime


@strawberry.type
class Banker:
    id: int
    first_name: str
    last_name: str
    firm: Optional[str]
    email: Optional[str]
    salesforce_contact_id: Optional[str]


@strawberry.type
class RecommendedBanker:
    banker: Banker
    last_interaction_at: Optional[datetime]
    recent_signals: List[Signal]
    outreach_draft: str
    reason: str


def _to_banker(model: BankerModel) -> Banker:
    return Banker(
        id=model.id,
        first_name=model.first_name,
        last_name=model.last_name,
        firm=model.firm,
        email=model.email,
        salesforce_contact_id=model.salesforce_contact_id,
    )


def _to_signal(model: SignalModel) -> Signal:
    return Signal(
        id=model.id,
        kind=model.kind,
        title=model.title,
        description=model.description,
        source_url=model.source_url,
        occurred_at=model.occurred_at,
    )


def _to_interaction(model: InteractionModel) -> Interaction:
    return Interaction(
        id=model.id,
        interaction_type=model.interaction_type,
        subject=model.subject,
        notes=model.notes,
        occurred_at=model.occurred_at,
    )


def _to_recommended_banker(rec: BankerRecommendation) -> RecommendedBanker:
    return RecommendedBanker(
        banker=_to_banker(rec.banker),
        last_interaction_at=rec.last_interaction_at,
        recent_signals=[_to_signal(s) for s in rec.recent_signals],
        outreach_draft=rec.outreach_draft,
        reason=rec.reason,
    )


@strawberry.input
class BankerInput:
    first_name: str
    last_name: str
    firm: Optional[str] = None
    email: Optional[str] = None
    salesforce_contact_id: Optional[str] = None


@strawberry.input
class InteractionInput:
    banker_id: int
    interaction_type: str
    subject: Optional[str] = None
    notes: Optional[str] = None
    occurred_at: Optional[datetime] = None


@strawberry.input
class SignalInput:
    banker_id: int
    kind: str
    title: str
    description: Optional[str] = None
    source_url: Optional[str] = None
    occurred_at: Optional[datetime] = None


def get_db_from_info(info) -> Session:
    return info.context["db"]


@strawberry.type
class Query:
    @strawberry.field
    def recommended_bankers(self, info, limit: int = 20) -> List[RecommendedBanker]:
        db = get_db_from_info(info)
        recs = get_recommended_bankers(db=db, limit=limit)
        return [_to_recommended_banker(r) for r in recs]

    @strawberry.field
    def bankers(self, info, search: Optional[str] = None, limit: int = 50) -> List[Banker]:
        db = get_db_from_info(info)
        query = db.query(BankerModel)
        if search:
            like = f"%{search}%"
            query = query.filter(
                (BankerModel.first_name.ilike(like))
                | (BankerModel.last_name.ilike(like))
                | (BankerModel.firm.ilike(like))
            )
        query = query.order_by(BankerModel.last_name.asc(), BankerModel.first_name.asc()).limit(limit)
        return [_to_banker(b) for b in query.all()]


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_banker(self, info, input: BankerInput) -> Banker:
        db = get_db_from_info(info)
        banker = BankerModel(
            first_name=input.first_name,
            last_name=input.last_name,
            firm=input.firm,
            email=input.email,
            salesforce_contact_id=input.salesforce_contact_id,
        )
        db.add(banker)
        db.commit()
        db.refresh(banker)
        return _to_banker(banker)

    @strawberry.mutation
    def record_interaction(self, info, input: InteractionInput) -> Interaction:
        db = get_db_from_info(info)
        interaction = InteractionModel(
            banker_id=input.banker_id,
            interaction_type=input.interaction_type,
            subject=input.subject,
            notes=input.notes,
            occurred_at=input.occurred_at or datetime.utcnow(),
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return _to_interaction(interaction)

    @strawberry.mutation
    def upsert_signal(self, info, input: SignalInput) -> Signal:
        db = get_db_from_info(info)
        signal = SignalModel(
            banker_id=input.banker_id,
            kind=input.kind,
            title=input.title,
            description=input.description,
            source_url=input.source_url,
            occurred_at=input.occurred_at or datetime.utcnow(),
        )
        db.add(signal)
        db.commit()
        db.refresh(signal)
        return _to_signal(signal)


schema = strawberry.Schema(query=Query, mutation=Mutation)

