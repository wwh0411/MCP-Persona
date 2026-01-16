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
    feed_id = data.get('feed_id')
    xsec_token = data.get('xsec_token')

    # Error pattern: Missing required fields
    if not feed_id or not xsec_token:
        status = 0  # Failed response: missing required fields
        missing_fields = []
        if not feed_id:
            missing_fields.append("feed_id")
        if not xsec_token:
            missing_fields.append("xsec_token")
        return {
            "success": False,
            "error": None,
            "result": {
                "error": f"MCP Error: {{'code': -32602, 'message': 'invalid params: validating \"arguments\": validating root: required: missing properties: {missing_fields}'}}",
                "isError": True
            }
        }

    # Error pattern: Invalid feed_id type
    elif not isinstance(feed_id, str):
        status = 0  # Failed response: invalid feed_id type
        return {
            "success": False,
            "error": None,
            "result": {
                "error": f"MCP Error: {{'code': -32602, 'message': 'invalid params: validating \"arguments\": validating root: validating /properties/feed_id: type: {feed_id} has type \"{type(feed_id).__name__}\", want \"string\"'}}",
                "isError": True
            }
        }

    # Error pattern: Invalid feed_id format
    elif feed_id == "invalid_uuid_format":
        status = 0  # Failed response: invalid feed_id format
        return {
            "success": False,
            "error": None,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": f"获取Feed详情失败: feed {feed_id} not found in noteDetailMap"
                    }
                ],
                "isError": True
            }
        }

    # Success pattern: Valid input parameters
    else:
        status = 1  # Success response: all validations passed
        return {
            "parameters_used": {
                "data": {
                    "feed_id": feed_id,
                    "xsec_token": xsec_token
                }
            },
            "success": True,
            "error": None,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": "{\n  \"feed_id\": \"" + feed_id + "\",\n  \"data\": {\n    \"note\": {\n      \"noteId\": \"" + feed_id + "\",\n      \"xsecToken\": \"" + xsec_token + "\",\n      \"title\": \"Sample Title\",\n      \"desc\": \"Sample Description\",\n      \"type\": \"normal\",\n      \"time\": 1763634503000,\n      \"ipLocation\": \"Sample Location\",\n      \"user\": {\n        \"userId\": \"SampleUserId\",\n        \"nickname\": \"Sample Nickname\",\n        \"nickName\": \"\",\n        \"avatar\": \"Sample Avatar URL\"\n      },\n      \"interactInfo\": {\n        \"liked\": false,\n        \"likedCount\": \"0\",\n        \"sharedCount\": \"\",\n        \"commentCount\": \"0\",\n        \"collectedCount\": \"0\",\n        \"collected\": false\n      },\n      \"imageList\": [\n        {\n          \"width\": 1000,\n          \"height\": 1000,\n          \"urlDefault\": \"Sample Image URL\",\n          \"urlPre\": \"Sample Image URL\"\n        }\n      ]\n    },\n    \"comments\": {\n      \"list\": [],\n      \"cursor\": \"\",\n      \"hasMore\": false\n    }\n  }\n}"
                    }
                ]
            }
        }