import uuid
import logging
from time import perf_counter

logger = logging.getLogger(__name__)


class RequestInterceptor:

    def __init__(self, agent_registry, tool_registry, tenant_registry, permission_manager, policy_manager, executor, auditor):
        self.agent_registry = agent_registry
        self.tool_registry = tool_registry
        self.tenant_registry = tenant_registry

        self.permission_manager = permission_manager
        self.policy_manager = policy_manager

        self.executor = executor
        self.audit_logger = auditor


    def _deny(self, request_id, agent_id, tool_id, tenant_id, reason, start_time):
        duration_ms = (perf_counter() - start_time) * 1000

        self.audit_logger.log_event(
            request_id=request_id,
            agent_id=agent_id,
            tenant_id=tenant_id,
            tool_id=tool_id,
            # decision="DENY",
            reason=reason,
            result=None,
            status="REJECTED",
            invoked=False,
            duration_ms=round(duration_ms, 2)
        )

        return {
            "request_id": request_id,
            "agent_id": agent_id,
            "tenant_id": tenant_id,
            "tool_id": tool_id,
            "decision": "DENY",
            "status": "REJECTED",
            "error": reason,
            "duration_ms": round(duration_ms, 2)
        }

    def execute(self, agent_id, tool_id, arguments):
        request_id = str(uuid.uuid4())
        start_time = perf_counter()

        tenant_id = None

        # 1. Validate incoming request
        if not isinstance(agent_id, str) or not agent_id.strip():
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Invalid agent ID", start_time
            )

        if not isinstance(tool_id, str) or not tool_id.strip():
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Invalid tool ID", start_time
            )

        if not isinstance(arguments, dict):
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Invalid tool arguments", start_time
            )


        # 2. Resolve agent identity
        agent = self.agent_registry.get_agent(agent_id)

        if agent is None:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Agent not registered", start_time
            )

        tenant_id = agent.tenant_id


        # 3. Validate tenant
        tenant = self.tenant_registry.get_tenant(tenant_id)

        if tenant is None or tenant.tenant_id != agent.tenant_id:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Invalid or unregistered tenant", start_time
            )


        # 4. Resolve requested tool
        tool = self.tool_registry.get_tool(tool_id)

        if tool is None:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Tool not registered", start_time
            )


        # 5. Check agent permissions
        try: 
            allowed, reason = self.permission_manager.has_permission(agent, tool)

        except Exception:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Permission evaluation failed", start_time
            )

        if allowed is not True:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, reason, start_time
            )


        # 6. Evaluate contextual policies
        try:
            allowed, reason = self.policy_manager.evaluate(agent, tool, arguments)

        except Exception:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, "Policy evaluation failed", start_time
            )

        if allowed is not True:
            return self._deny(
                request_id, agent_id, tool_id,
                tenant_id, reason, start_time
            )


        # 7. Execute the authorized tool
        try:
            execution = self.executor.execute(tool, arguments)

            if not isinstance(execution, dict):
                raise TypeError("Executor returned an invalid response")

        except Exception:
            execution = {
                "status": "FAILED",
                "result": None,
                "error": "Internal execution error",
                "invoked": None,
                "duration_ms": None
            }


        # 8. Collect execution details
        duration_ms = (perf_counter() - start_time) * 1000
        status = execution.get("status", "FAILED")
        invoked = execution.get("invoked")
        result = execution.get("result")


        # 9. Record execution event
        self.audit_logger.log_event(
            request_id=request_id,
            agent_id=agent_id,
            tenant_id=tenant_id,
            tool_id=tool_id,
            # decision="ALLOW",
            reason="Permission and policy checks passed",
            result=result,
            status=status,
            invoked=invoked,
            duration_ms=round(duration_ms, 2)
        )


        # 10. Return response to agent
        return {
            "request_id": request_id,
            "agent_id": agent_id,
            "tenant_id": tenant_id,
            "tool_id": tool_id,
            "decision": "ALLOW",
            "status": status,
            "result": execution.get("result"),
            "error": execution.get("error"),
            "tool_invoked": invoked,
            "duration_ms": round(duration_ms, 2),
            "tool_duration_ms": execution.get("duration_ms")
        }