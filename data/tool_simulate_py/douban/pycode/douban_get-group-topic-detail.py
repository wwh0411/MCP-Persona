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
    topic_id = data.get('id')

    # Pattern 1: Successful response with valid topic ID
    if isinstance(topic_id, str) and topic_id.isdigit() and len(topic_id) > 0:
        status = 1  # Success response
        return {
            "parameters_used": {
                "data": {
                    "id": topic_id
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "Sample content text",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }

    # Pattern 2: Error due to missing 'id' field
    elif 'id' not in data:
        status = 0  # Failed response
        return {
            "parameters_used": {
                "data": {}
            },
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Pattern 3: Error due to invalid 'id' type (not a string)
    elif not isinstance(topic_id, str):
        status = 0  # Failed response
        return {
            "parameters_used": {
                "data": {
                    "id": topic_id
                }
            },
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Pattern 4: Error due to empty 'id' string
    elif topic_id == "":
        status = 0  # Failed response
        return {
            "parameters_used": {
                "data": {
                    "id": ""
                }
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='MCP error -32602: Douban group topic ID must be provided', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Default case: Unhandled scenario
    else:
        status = 0  # Failed response
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": "Unhandled error scenario",
            "result": None
        }