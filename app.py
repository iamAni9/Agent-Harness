from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, Query, Request
from pydantic import BaseModel, Field

from main import build_harness
from request_interceptor import RequestInterceptor


class ExecuteToolRequest(BaseModel):
    agent_id: str = Field(..., description="ID of the requesting agent")
    tool_id: str = Field(..., description="ID of the tool to execute")
    arguments: dict[str, Any] = Field(
        default_factory=dict,
        description="Keyword arguments forwarded to the tool",
    )


class ExecuteToolResponse(BaseModel):
    request_id: str
    agent_id: str
    tenant_id: str | None = None
    tool_id: str
    decision: str
    status: str
    result: Any = None
    error: str | None = None
    tool_invoked: bool | None = None
    duration_ms: float
    tool_duration_ms: float | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.interceptor = build_harness()
    yield


app = FastAPI(
    title="Agent Harness API",
    description="Policy-enforced tool execution gateway for AI agents.",
    version="1.0.0",
    lifespan=lifespan,
)


def get_interceptor(request: Request) -> RequestInterceptor:
    interceptor = getattr(request.app.state, "interceptor", None)
    if interceptor is None:
        interceptor = build_harness()
        request.app.state.interceptor = interceptor
    return interceptor


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/execute", response_model=ExecuteToolResponse)
def execute_tool(
    payload: ExecuteToolRequest,
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> dict[str, Any]:
    return interceptor.execute(
        agent_id=payload.agent_id,
        tool_id=payload.tool_id,
        arguments=payload.arguments,
    )


@app.get("/agents")
def list_agents(
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> list[dict[str, Any]]:
    return [
        {
            "agent_id": agent.agent_id,
            "name": agent.name,
            "tenant_id": agent.tenant_id,
            "permission_profile_id": agent.permission_profile_id,
        }
        for agent in interceptor.agent_registry.list_agents()
    ]


@app.get("/tools")
def list_tools(
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> list[dict[str, Any]]:
    return [
        {
            "tool_id": tool.tool_id,
            "name": tool.name,
            "description": tool.description,
        }
        for tool in interceptor.tool_registry.list_tools()
    ]


@app.get("/tenants")
def list_tenants(
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> list[dict[str, Any]]:
    return [
        {
            "tenant_id": tenant.tenant_id,
            "name": tenant.name,
        }
        for tenant in interceptor.tenant_registry.list_tenants()
    ]


@app.get("/permission-profiles")
def list_permission_profiles(
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> list[dict[str, Any]]:
    profiles = interceptor.permission_manager.permission_profile_registry.list_permission_profiles()
    return [
        {
            "permission_profile_id": profile.permission_profile_id,
            "tenant_id": profile.tenant_id,
            "description": profile.description,
            "permissions": profile.permissions,
        }
        for profile in profiles
    ]


@app.get("/audit/events")
def list_audit_events(
    agent_id: str | None = Query(default=None),
    tool_id: str | None = Query(default=None),
    status: str | None = Query(default=None),
    limit: int | None = Query(default=None, ge=1),
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> list[dict[str, Any]]:
    events = interceptor.audit_logger.get_events()
    if agent_id is not None:
        events = [e for e in events if e.get("agent_id") == agent_id]
    if tool_id is not None:
        events = [e for e in events if e.get("tool_id") == tool_id]
    if status is not None:
        events = [e for e in events if e.get("status") == status]
    if limit is not None:
        events = events[-limit:]
    return events


@app.post("/reload")
def reload_harness(request: Request) -> dict[str, str]:
    request.app.state.interceptor = build_harness()
    return {"status": "reloaded"}
