# Enterprise Agent Harness

A lightweight Python security and policy gateway that sits between AI agents and the tools they invoke. Every tool call passes through identity resolution, permission checks, tenant-scoped policy evaluation, controlled execution, and audit logging.

## High-Level Architecture

![High-Level Architecture](docs/architecture.png)

The harness is split into three parts:

1. **Control Panel** — In-memory registries (`AgentRegistry`, `TenantRegistry`, `ToolRegistry`, `PermissionProfileRegistry`) loaded from `config/identities.json`.
2. **Harness Engine** — `RequestInterceptor` coordinates the request lifecycle:
   - **Permission Manager** checks whether the agent's permission profile allows the requested tool.
   - **Policy Manager** (`PolicyManager` + `CustomHandler`) evaluates the tenant's rules in `config/policies1.json` against the request arguments.
   - **Executor** (`ToolExecuter`) invokes the matching handler only after both checks pass.
3. **Auditor** — `Auditor` records every allowed, rejected, and failed request along with timing and execution metadata.

## Project Structure

```text
.
├── app.py                  # FastAPI service exposing the harness over HTTP
├── main.py                 # Harness builder (build_harness) and CLI demo
├── request_interceptor.py  # Core validation, authorization, and execution pipeline
├── permission_manager.py   # Role/profile-based tool access checks
├── policy_manager.py       # Tenant policy lookup and handler dispatch
├── custom_handler.py       # Per-tool argument and policy validators
├── tool_executer.py        # Safe tool invocation wrapper with timing
├── auditor.py              # In-memory audit event logger
├── agent/
│   ├── models.py           # Agent, Tool, Tenant, PermissionProfile models
│   └── registry.py         # In-memory registries
├── config/
│   ├── identities.json     # Tenants, permission profiles, and agents
│   └── policies1.json      # Per-tenant tool policies
├── tools/                  # Simulated tool implementations
│   ├── read_document.py
│   ├── search_database.py
│   ├── send_email.py
│   ├── execute_command.py
│   └── api_call.py
└── requirements.txt
```

## Supported Tools

| Tool ID | Purpose | Policy Check (`CustomHandler`) |
| --- | --- | --- |
| `read_document` | Read an internal document | `document_id` in `allowed_document_ids` |
| `search_database` | Query an enterprise dataset | `dataset` in `allowed_datasets` |
| `send_email` | Send an email | `recipient` in `allowed_recipients` |
| `execute_command` | Run an approved command | `command` in `approved_commands` |
| `api_call` | Call an external service | `service` in `approved_services` and `operation` in `approved_operations` |

> All implementations under `tools/` are simulated mocks.

## Configuration

### Identities (`config/identities.json`)

Defines `tenants`, `permission_profiles`, and `agents`. Each agent belongs to a tenant and points to a `permission_profile_id` with boolean flags per tool (missing tools default to denied):

```json
{
  "tenants": [
    { "tenant_id": "tenant_1", "name": "Tilda Research" }
  ],
  "permission_profiles": [
    {
      "permission_profile_id": "tenant_1_research",
      "tenant_id": "tenant_1",
      "description": "Research agent permissions",
      "permissions": {
        "read_document": true,
        "search_database": true,
        "send_email": true,
        "execute_command": false,
        "api_call": true
      }
    }
  ],
  "agents": [
    {
      "agent_id": "agent_001",
      "name": "Research Agent",
      "tenant_id": "tenant_1",
      "permission_profile_id": "tenant_1_research"
    }
  ]
}
```

### Tenant Policies (`config/policies1.json`)

Defines argument-level constraints scoped by `tenant_id` and `tool_id`:

```json
{
  "tenant_1": {
    "read_document": {
      "allowed_document_ids": ["doc_1", "doc_2"]
    },
    "search_database": {
      "allowed_datasets": ["ani_readonly"]
    },
    "send_email": {
      "allowed_recipients": ["you@tildaresearch.com", "me@tildaresearch.com"],
      "confidential_recipients": ["security@tildaresearch.com"]
    },
    "execute_command": {
      "approved_commands": ["health_check", "status_check"]
    },
    "api_call": {
      "approved_services": ["tilda-research-api"]
    }
  }
}
```

*Note: `confidential_recipients` is present in config as metadata and is not currently enforced by `CustomHandler._check_send_email`.*

## Setup & Running

Requires **Python 3.9+**.

```bash
python -m venv .venv
source .venv/bin/activate       # macOS / Linux
# .venv\Scripts\activate      # Windows PowerShell

pip install -r requirements.txt
```

### Run the CLI demo

```bash
python main.py
```

### Run the FastAPI server

```bash
uvicorn app:app --reload
```

Interactive API docs are available at `http://127.0.0.1:8000/docs`.

#### Endpoints

- `GET /health` — Service health check
- `POST /execute` — Run a tool request through `RequestInterceptor`
- `GET /agents` — List registered agents
- `GET /tools` — List registered tools
- `GET /tenants` — List registered tenants
- `GET /permission-profiles` — List permission profiles
- `GET /audit/events` — Query audit logs (`agent_id`, `tool_id`, `status`, `limit`)
- `POST /reload` — Reload `config/identities.json` and `config/policies1.json`

Example request:

```bash
curl -X POST http://127.0.0.1:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent_001",
    "tool_id": "read_document",
    "arguments": { "document_id": "doc_1" }
  }'
```

## Using in Python

Call `RequestInterceptor.execute()` directly instead of invoking tool functions on their own:

```python
from main import build_harness

interceptor = build_harness()
response = interceptor.execute(
    agent_id="agent_001",
    tool_id="read_document",
    arguments={"document_id": "doc_1"},
)
print(response)
```

## Current Limitations & Production Considerations

This repository is a lightweight prototype. The following capabilities are not yet production-ready:

- **10,000 concurrent agents:** In-memory registries and local state are not shared across multiple service instances. Horizontal scaling, shared storage, and load testing are required.
- **Multi-tenant isolation:** Tenant IDs and profile ownership are checked in application logic, but production systems also need authenticated identities, tenant-scoped data access, and database-level isolation controls.
- **Central policy management:** Policies currently come from JSON configuration. A production control plane needs authenticated policy administration, validation, versioning, and safe distribution of policy updates.
- **MCP and multiple SDKs:** `RequestInterceptor` provides a common internal interface and `app.py` adds a basic FastAPI wrapper, but authenticated REST access, dedicated MCP servers, installable SDKs, and framework adapters still need to be implemented and tested.
- **Prompt injection:** A retrieved document or API response may contain malicious instructions. Tool results should be treated as untrusted data; authorization must remain independent of model-provided instructions. The current authorization checks alone do not prevent an LLM from being influenced by such content.
- **Confidential data leakage:** An allowlisted email recipient check is not a complete DLP solution. Trusted data classification, provenance, and outgoing-content inspection are needed. A configured `confidential_recipients` list is not enforced unless the handler explicitly implements that check.
- **Repeated denied actions:** A shared rate limiter and alerting are needed to detect repeated attempts across multiple service instances.
- **Tool timeouts and isolation:** A thread-based timeout does not forcibly stop a running Python function. Production execution of blocking or untrusted tools should use isolated workers with enforceable resource and execution limits.
- **Audit durability:** In-memory audit events are lost when the process exits. Production audit storage should be durable, access-controlled, and protected against tampering.
- **Secrets and real integrations:** Real enterprise credentials should be stored in a secrets manager and never placed in source code, JSON policies, or audit logs.
