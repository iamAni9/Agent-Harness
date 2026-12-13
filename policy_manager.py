from custom_handler import CustomHandler

class PolicyManager:
    def __init__(self, policies):
        self.policies = policies
        self.custom_handlers = CustomHandler()

    def evaluate(self, agent, tool, arguments):
        if agent is None or tool is None:
            return False, "Invalid agent or tool"

        if not isinstance(arguments, dict):
            return False, "Invalid tool arguments type. Expected a dictionary."

        tenant_policy = self.policies.get(agent.tenant_id)

        if not isinstance(tenant_policy, dict):
            return False, "No policy configured for this tenant, or the policy is not a dictionary."

        tool_policy = tenant_policy.get(tool.tool_id)

        if not isinstance(tool_policy, dict):
            return False, "No policy configured for this tool, or the policy is not a dictionary."

        # Hardcoded handlers for tools mentioned in assignment doc
        handlers = {
            "read_document": self.custom_handlers._check_read_document,
            "search_database": self.custom_handlers._check_search_database,
            "send_email": self.custom_handlers._check_send_email,
            "execute_command": self.custom_handlers._check_execute_command,
            "external_api": self.custom_handlers._check_api_call
        }

        handler = handlers.get(tool.tool_id)

        if handler is None:
            return False, "Unknown tool"

        return handler(agent, tool_policy, arguments)

