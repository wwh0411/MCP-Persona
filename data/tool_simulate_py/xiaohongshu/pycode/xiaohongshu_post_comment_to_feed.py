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
    content = data.get('content')

    # Error pattern: Missing required fields
    if not feed_id or not xsec_token or content is None:
        status = 0  # Failed response: missing required fields
        missing_fields = []
        if not feed_id:
            missing_fields.append("feed_id")
        if not xsec_token:
            missing_fields.append("xsec_token")
        if content is None:
            missing_fields.append("content")
        return {
            "success": False,
            "error": None,
            "result": {
                "error": f"MCP Error: {{'code': -32602, 'message': 'invalid params: validating \"arguments\": validating root: required: missing properties: {missing_fields}'}}",
                "isError": True
            }
        }

    # Error pattern: Invalid content type
    if not isinstance(content, str):
        status = 0  # Failed response: invalid content type
        return {
            "success": False,
            "error": None,
            "result": {
                "error": f"MCP Error: {{'code': -32602, 'message': 'invalid params: validating \"arguments\": validating root: validating /properties/content: type: {content} has type \"{type(content).__name__}\", want \"string\"'}}",
                "isError": True
            }
        }

    # Error pattern: Invalid feed_id format
    if feed_id.startswith("invalid_feed_id"):
        status = 0  # Failed response: invalid feed_id
        return {
            "success": False,
            "error": None,
            "result": {
                "error": "",
                "isError": True
            }
        }

    # Error pattern: Empty content
    if content == "":
        status = 0  # Failed response: empty content
        return {
            "success": False,
            "error": None,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": "发表评论失败: 缺少content参数"
                    }
                ],
                "isError": True
            }
        }

    # Error pattern: System error due to null xsec_token
    if xsec_token is None:
        status = 0  # Failed response: system error
        return {
            "success": False,
            "error": None,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": "工具 post_comment_to_feed 执行时发生内部错误: context deadline exceeded\n\n请查看服务端日志获取详细信息。"
                    }
                ],
                "isError": True
            }
        }

    # Success pattern: Valid input
    status = 1  # Success response: all validations passed
    return {
        "parameters_used": {
            "data": {
                "feed_id": feed_id,
                "xsec_token": xsec_token,
                "content": content
            }
        },
        "success": True,
        "error": None,
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": f"评论发表成功 - Feed ID: {feed_id}"
                }
            ]
        }
    }