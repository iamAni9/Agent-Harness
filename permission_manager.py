class PermissionManager:
    def __init__(self, permission_profile_registry):
        self.permission_profile_registry = permission_profile_registry

    def has_permission(self, agent, tool):
        if agent is None or tool is None:
            return False, "Invalid agent or tool"

        permission_profile = self.permission_profile_registry.get_permission_profile(agent.permission_profile_id)

        if permission_profile is None:
            return False

        if permission_profile.tenant_id != agent.tenant_id:
            return False

        permission = permission_profile.permissions.get(tool.tool_id, False)

        if permission is not True:
            return False

        return True, "Permission granted."