from datetime import date, timedelta

from sqlmodel import JSON, Field, col, func, select

from pystonic.common import context
from pystonic.orm.database import get_session
from pystonic.orm.models import DBModel
from pystonic.utils.dateutil import utcnow


class AgentSession(DBModel, table=True):
    __tablename__ = "agent_sessions"  # type: ignore

    agent: str = Field(nullable=False, description="智能体 UUID")
    user: str = Field(nullable=False, default="guest", description="所属用户")
    title: str = Field(nullable=True, default="", description="会话标题")


class AgentCallback(DBModel, table=True):
    __tablename__ = "agent_callbacks"  # type: ignore

    creator: str = Field(nullable=False, description="User UUID")
    agent_uuid: str = Field(nullable=False, description="Agent UUID")
    session_uuid: str = Field(nullable=False, description="Session UUID")
    model: str = Field(nullable=False, description="Model name")
    total_tokens: int = Field(nullable=True, default=0, description="Total tokens")
    prompt_tokens: int = Field(nullable=True, default=0, description="Prompt_tokens")
    completion_tokens: int = Field(
        nullable=True, default=0, description="Completion tokens"
    )
    total_cost: float = Field(nullable=True, default=0.0, description="Total Fost")

    success_requests: int = Field(
        nullable=False, default=0, description="success requests"
    )
    failed_requests: int = Field(
        nullable=False, default=0, description="failed requests"
    )
    total_requests: int = Field(nullable=False, default=0, description="total requests")
    total_latency: float = Field(nullable=False, default=0, description="total latency")
    latencies: list[float] = Field(
        nullable=False,
        default=[],
        sa_type=JSON,
        description="per-request latencies (ms), json",
    )

    @classmethod
    def token_usage(
        cls, days: int = 7, agent_uuid: str | None = None, model: str | None = None
    ):
        since = utcnow(-timedelta(days=days))
        filters = [
            AgentCallback.creator == (context.account() or "guest"),
            col(AgentCallback.created_at) >= since,
        ]
        if agent_uuid:
            filters.append(col(AgentCallback.agent_uuid) == agent_uuid)
        if model:
            filters.append(col(AgentCallback.model) == model)
        stm = (
            select(
                func.date(AgentCallback.created_at).label("day"),
                func.coalesce(func.sum(AgentCallback.prompt_tokens), 0).label("prompt"),
                func.coalesce(func.sum(AgentCallback.completion_tokens), 0).label(
                    "completion"
                ),
                func.count(col(AgentCallback.id)).label("calls"),
            )
            .where(*filters)
            .group_by(func.date(AgentCallback.created_at))
            .order_by(func.date(AgentCallback.created_at))
        )

        with get_session() as session:
            rows = session.exec(stm).all()
        daily = {
            row.day.isoformat() if isinstance(row.day, date) else str(row.day): {  # type: ignore
                "prompt": int(row.prompt),  # type: ignore
                "completion": int(row.completion),  # type: ignore
                "calls": int(row.calls),  # type: ignore
            }
            for row in rows
        }

        labels, prompt, completion = [], [], []
        for i in range(days - 1, -1, -1):
            day = (utcnow() - timedelta(days=i)).date()
            key = day.isoformat()
            labels.append(day.strftime("%m-%d"))
            entry = daily.get(key, {"prompt": 0, "completion": 0, "calls": 0})
            prompt.append(entry["prompt"])
            completion.append(entry["completion"])

        totals = {
            "prompt": sum(v["prompt"] for v in daily.values()),
            "completion": sum(v["completion"] for v in daily.values()),
            "calls": sum(v["calls"] for v in daily.values()),
        }

        return {
            "days": labels,
            "prompt": prompt,
            "completion": completion,
            "total_prompt": totals["prompt"],
            "total_completion": totals["completion"],
            "total_tokens": totals["prompt"] + totals["completion"],
            "total_calls": totals["calls"],
        }
