from __future__ import annotations

from fastapi import Depends, FastAPI
from strawberry.fastapi import GraphQLRouter

from .db import Base, engine, get_db
from .graphql_schema import schema

app = FastAPI(title="PE Deal Sourcing AI")


Base.metadata.create_all(bind=engine)


graphql_app = GraphQLRouter(
    schema,
    context_getter=lambda request, db=Depends(get_db): {"request": request, "db": db},
)


app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

