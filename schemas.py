from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ExecuteToolRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "agent_id": "agent_001",
                    "tool_id": "read_document",
                    "arguments": {"document_id": "doc_1"},
                }
            ]
        }
    )

    agent_id: str = Field(
        ...,
        description="Registered agent ID (e.g. 'agent_001' or 'agent_002')",
        examples=["agent_001"],
    )
    tool_id: str = Field(
        ...,
        description="Registered tool ID (working tools: 'read_document', 'execute_command')",
        examples=["read_document"],
    )
    arguments: dict[str, Any] = Field(
        default_factory=dict,
        description="Keyword arguments forwarded to the tool",
        examples=[{"document_id": "doc_1"}],
    )


class ExecuteToolResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "request_id": "f04f490e-e14a-4835-a4b8-34f140ca7ef4",
                    "agent_id": "agent_001",
                    "tenant_id": "tenant_1",
                    "tool_id": "read_document",
                    "decision": "ALLOW",
                    "status": "SUCCESS",
                    "result": {
                        "status": True,
                        "message": "Document read: doc_1",
                        "data": "This is the content of the document.",
                    },
                    "error": None,
                    "tool_invoked": True,
                    "duration_ms": 0.01,
                    "tool_duration_ms": 0.0,
                }
            ]
        }
    )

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


class AgentResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "agent_id": "agent_001",
                    "name": "Research Agent",
                    "tenant_id": "tenant_1",
                    "permission_profile_id": "tenant_1_research",
                }
            ]
        }
    )

    agent_id: str
    name: str
    tenant_id: str
    permission_profile_id: str


class ToolResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "tool_id": "read_document",
                    "name": "Read Document",
                    "description": "Read internal documents",
                }
            ]
        }
    )

    tool_id: str
    name: str
    description: str


class TenantResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "tenant_id": "tenant_1",
                    "name": "Tilda Research",
                }
            ]
        }
    )

    tenant_id: str
    name: str


class PermissionProfileResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "permission_profile_id": "tenant_1_research",
                    "tenant_id": "tenant_1",
                    "description": "Research agent permissions",
                    "permissions": {
                        "read_document": True,
                        "search_database": True,
                        "send_email": True,
                        "execute_command": False,
                        "api_call": True,
                    },
                }
            ]
        }
    )

    permission_profile_id: str
    tenant_id: str
    description: str
    permissions: dict[str, bool]


class AuditEventResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "timestamp": "2026-12-13T13:30:00+00:00",
                    "request_id": "f04f490e-e14a-4835-a4b8-34f140ca7ef4",
                    "agent_id": "agent_001",
                    "tenant_id": "tenant_1",
                    "tool_id": "read_document",
                    "reason": "Permission and policy checks passed",
                    "result": {
                        "status": True,
                        "message": "Document read: doc_1",
                        "data": "This is the content of the document.",
                    },
                    "status": "SUCCESS",
                    "invoked": True,
                    "duration_ms": 0.01,
                }
            ]
        }
    )

    timestamp: str
    request_id: str
    agent_id: str
    tenant_id: str | None = None
    tool_id: str
    reason: str
    result: Any = None
    status: str
    invoked: bool | None = None
    duration_ms: float


class StatusResponse(BaseModel):
    status: str
