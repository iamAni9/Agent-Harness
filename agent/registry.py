class AgentRegistry:
    def __init__(self):
        self.agents = {}

    def register_agent(self, agent):
        if agent.agent_id in self.agents:
            raise ValueError(f"Agent with ID {agent.agent_id} is already registered.")
        self.agents[agent.agent_id] = agent

    def get_agent(self, agent_id):
        return self.agents.get(agent_id)

    def list_agents(self):
        return list(self.agents.values())

class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register_tool(self, tool):
        if tool.tool_id in self.tools:
            raise ValueError(f"Tool with ID {tool.tool_id} is already registered.")
        self.tools[tool.tool_id] = tool

    def get_tool(self, tool_id):
        return self.tools.get(tool_id)

    def list_tools(self):
        return list(self.tools.values())

class TenantRegistry:
    def __init__(self):
        self.tenants = {}

    def register_tenant(self, tenant):
        if tenant.tenant_id in self.tenants:
            raise ValueError(f"Tenant with ID {tenant.tenant_id} is already registered.")
        self.tenants[tenant.tenant_id] = tenant

    def get_tenant(self, tenant_id):
        return self.tenants.get(tenant_id)

    def list_tenants(self):
        return list(self.tenants.values())

class PermissionProfileRegistry:
    def __init__(self):
        self.permission_profiles = {}

    def register_permission_profile(self, permission_profile):
        if permission_profile.permission_profile_id in self.permission_profiles:
            raise ValueError(f"Permission profile with ID {permission_profile.permission_profile_id} is already registered.")
        self.permission_profiles[permission_profile.permission_profile_id] = permission_profile

    def get_permission_profile(self, permission_profile_id):
        return self.permission_profiles.get(permission_profile_id)

    def list_permission_profiles(self):
        return list(self.permission_profiles.values())