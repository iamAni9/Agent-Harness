class Agent:
    def __init__(self, name, agent_id, tenant_id, permission_profile_id):
        self.name = name
        self.agent_id = agent_id
        self.tenant_id = tenant_id
        self.permission_profile_id= permission_profile_id

class Tool:
    def __init__(self, name, tool_id, description):
        self.name = name
        self.tool_id = tool_id
        self.description = description

class Tenant:
    def __init__(self, name, tenant_id):
        self.name = name
        self.tenant_id = tenant_id

class PermissionProfile:
    def __init__(self, permission_profile_id, tenant_id, description, permissions: dict[str, bool]):
        self.permission_profile_id = permission_profile_id
        self.tenant_id = tenant_id
        self.description = description
        self.permissions = permissions