def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)
    data = parameters_used.get('data', {})
    channel = data.get('channel')
    name = data.get('name')
    timestamp = data.get('timestamp')

    # Error pattern: Missing required fields
    if not channel or not name or not timestamp:
        status = 0  # Failed response: missing required fields
        missing_fields = []
        if not channel:
            missing_fields.append("channel")
        if not name:
            missing_fields.append("name")
        if not timestamp:
            missing_fields.append("timestamp")
        return {
            "success": False,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": f"MCP error -32602: Input validation error: Invalid arguments for tool add_reaction_to_an_item: {missing_fields}",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": True
            }
        }

    # Error pattern: Invalid type for 'name'
    elif name is None:
        status = 0  # Failed response: invalid type for 'name'
        return {
            "success": False,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "MCP error -32602: Input validation error: Invalid arguments for tool add_reaction_to_an_item: [\n  {\n    \"code\": \"invalid_type\",\n    \"expected\": \"string\",\n    \"received\": \"null\",\n    \"path\": [\n      \"name\"\n    ],\n    \"message\": \"Expected string, received null\"\n  }\n]",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": True
            }
        }

    # Error pattern: Invalid timestamp format
    elif not isinstance(timestamp, str) or not timestamp.replace('.', '').isdigit():
        status = 0  # Failed response: invalid timestamp format
        return {
            "success": False,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "{\"error\":\"channel_not_found\",\"ok\":false,\"response_metadata\":{\"warnings\":[\"missing_charset\"]},\"warning\":\"missing_charset\"}",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": {
                    "error": "channel_not_found",
                    "ok": False,
                    "response_metadata": {
                        "warnings": [
                            "missing_charset"
                        ]
                    },
                    "warning": "missing_charset"
                },
                "isError": False
            }
        }

    # Success pattern: Valid input
    else:
        status = 1  # Success response: all validations passed
        return {
            "parameters_used": {
                "data": {
                    "channel": channel,
                    "timestamp": timestamp,
                    "name": name
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "{\"ok\":true,\"response_metadata\":{\"warnings\":[\"missing_charset\"]},\"warning\":\"missing_charset\"}",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": {
                    "ok": True,
                    "response_metadata": {
                        "warnings": [
                            "missing_charset"
                        ]
                    },
                    "warning": "missing_charset"
                },
                "isError": False
            }
        }