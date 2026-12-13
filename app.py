from contextlib import asynccontextmanager
from typing import Any

from fastapi import Body, Depends, FastAPI, Query, Request

from main import build_harness
from request_interceptor import RequestInterceptor
from schemas import (
    AgentResponse,
    AuditEventResponse,
    ExecuteToolRequest,
    ExecuteToolResponse,
    PermissionProfileResponse,
    StatusResponse,
    TenantResponse,
    ToolResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.interceptor = build_harness()
    yield


app = FastAPI(
    title="Agent Harness API",
    description=(
        "Policy-enforced tool execution gateway for AI agents.\n\n"
        "### Ready-to-use values from `config/identities.json` and `config/policies1.json`\n"
        "- **Agents:** `agent_001` (Research Agent), `agent_002` (Operations Agent)\n"
        "- **Tenant:** `tenant_1`\n"
        "- **Working `POST /execute` tools:**\n"
        "  - `read_document` with `{\"document_id\": \"doc_1\"}` or `{\"document_id\": \"doc_2\"}`\n"
        "  - `execute_command` (with `agent_002`) with `{\"command\": \"health_check\"}` or `{\"command\": \"status_check\"}`"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


def get_interceptor(request: Request) -> RequestInterceptor:
    interceptor = getattr(request.app.state, "interceptor", None)
    if interceptor is None:
        interceptor = build_harness()
        request.app.state.interceptor = interceptor
    return interceptor


@app.get(
    "/health",
    response_model=StatusResponse,
    summary="Health check",
    tags=["System"],
    responses={
        200: {
            "description": "Service is healthy",
            "content": {"application/json": {"example": {"status": "ok"}}},
        }
    },
)
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/execute",
    response_model=ExecuteToolResponse,
    summary="Execute a tool through the harness",
    description=(
        "Validates the request, checks agent permissions and tenant policies, "
        "executes the tool if allowed, and logs an audit event. "
        "Use the example dropdown below in Swagger UI to test working and denied requests."
    ),
    tags=["Execution"],
)
def execute_tool(
    payload: ExecuteToolRequest = Body(
        ...,
        openapi_examples={
            "read_document_success": {
                "summary": "Read document (SUCCESS)",
                "description": "agent_001 reads allowed document 'doc_1' (also valid: 'doc_2').",
                "value": {
                    "agent_id": "agent_001",
                    "tool_id": "read_document",
                    "arguments": {"document_id": "doc_1"},
                },
            },
            "execute_command_success": {
                "summary": "Execute command (SUCCESS)",
                "description": "agent_002 runs approved command 'health_check' (also valid: 'status_check').",
                "value": {
                    "agent_id": "agent_002",
                    "tool_id": "execute_command",
                    "arguments": {"command": "health_check"},
                },
            },
            "read_document_denied": {
                "summary": "Unauthorized document (DENY / REJECTED)",
                "description": "agent_001 requests 'doc_999', which is not in allowed_document_ids.",
                "value": {
                    "agent_id": "agent_001",
                    "tool_id": "read_document",
                    "arguments": {"document_id": "doc_999"},
                },
            },
            "send_email_denied": {
                "summary": "Unauthorized email recipient (DENY / REJECTED)",
                "description": "agent_002 tries to email an unapproved recipient.",
                "value": {
                    "agent_id": "agent_002",
                    "tool_id": "send_email",
                    "arguments": {
                        "recipient": "attacker@gmail.com",
                        "subject": "Report",
                        "body": "Confidential information",
                    },
                },
            },
        },
    ),
    interceptor: RequestInterceptor = Depends(get_interceptor),
) -> dict[str, Any]:
    return interceptor.execute(
        agent_id=payload.agent_id,
        tool_id=payload.tool_id,
        arguments=payload.arguments,
    )


@app.get(
    "/agents",
    response_model=list[AgentResponse],
    summary="List registered agents",
    tags=["Control Panel"],
)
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


@app.get(
    "/tools",
    response_model=list[ToolResponse],
    summary="List registered tools",
    tags=["Control Panel"],
)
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


@app.get(
    "/tenants",
    response_model=list[TenantResponse],
    summary="List registered tenants",
    tags=["Control Panel"],
)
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


@app.get(
    "/permission-profiles",
    response_model=list[PermissionProfileResponse],
    summary="List permission profiles",
    tags=["Control Panel"],
)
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


@app.get(
    "/audit/events",
    response_model=list[AuditEventResponse],
    summary="Query audit log events",
    description="Returns logged execution and denial events. All filters are optional.",
    tags=["Audit"],
)
def list_audit_events(
    agent_id: str | None = Query(
        default=None,
        description="Filter by agent ID (e.g. 'agent_001' or 'agent_002')",
        openapi_examples={
            "all": {"summary": "No filter", "value": None},
            "agent_001": {"summary": "Research Agent", "value": "agent_001"},
            "agent_002": {"summary": "Operations Agent", "value": "agent_002"},
        },
    ),
    tool_id: str | None = Query(
        default=None,
        description="Filter by tool ID (e.g. 'read_document', 'execute_command')",
        openapi_examples={
            "all": {"summary": "No filter", "value": None},
            "read_document": {"summary": "read_document", "value": "read_document"},
            "execute_command": {"summary": "execute_command", "value": "execute_command"},
        },
    ),
    status: str | None = Query(
        default=None,
        description="Filter by outcome status ('SUCCESS', 'REJECTED', or 'FAILED')",
        openapi_examples={
            "all": {"summary": "No filter", "value": None},
            "success": {"summary": "SUCCESS", "value": "SUCCESS"},
            "rejected": {"summary": "REJECTED", "value": "REJECTED"},
            "failed": {"summary": "FAILED", "value": "FAILED"},
        },
    ),
    limit: int | None = Query(
        default=None,
        ge=1,
        description="Return only the most recent N matching events",
        openapi_examples={
            "all": {"summary": "All events", "value": None},
            "latest_10": {"summary": "Latest 10", "value": 10},
        },
    ),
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


@app.post(
    "/reload",
    response_model=StatusResponse,
    summary="Reload identity and policy configs",
    description="Rebuilds the harness from config/identities.json and config/policies1.json.",
    tags=["System"],
    responses={
        200: {
            "description": "Configuration reloaded",
            "content": {"application/json": {"example": {"status": "reloaded"}}},
        }
    },
)
def reload_harness(request: Request) -> dict[str, str]:
    request.app.state.interceptor = build_harness()
    return {"status": "reloaded"}
