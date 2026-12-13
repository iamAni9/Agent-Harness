from time import perf_counter


class ToolExecuter:
    def __init__(self, tool_handlers):
        self.tool_handlers = tool_handlers

    def execute(self, tool, arguments):
        handler = self.tool_handlers.get(tool.tool_id)

        if handler is None:
            return {
                "status": "FAILED",
                "error": "Tool implementation not found",
                "result": None,
                "invoked": False,
                "duration_ms": None
            }

        start_time = perf_counter()
        try:
            result = handler(**arguments)
            duration_ms = round((perf_counter() - start_time) * 1000, 2)
            return {
                "status": "SUCCESS",
                "error": None,
                "result": result,
                "invoked": True,
                "duration_ms": duration_ms
            }
        except Exception as e:
            duration_ms = round((perf_counter() - start_time) * 1000, 2)
            return {
                "status": "FAILED",
                "error": str(e),
                "result": None,
                "invoked": True,
                "duration_ms": duration_ms
            }