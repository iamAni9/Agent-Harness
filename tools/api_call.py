def api_call(command):
    return {
        "status": True,
        "message": f"API call executed: {command}",
        "data": "This is the data returned by the API call."
    }