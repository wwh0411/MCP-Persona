def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    import json

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)

    # Extract data and params from input
    data = parameters_used.get('data', {}).get('data', {})
    params = parameters_used.get('data', {}).get('params', {})

    # Validation rules
    emails = data.get('emails', [])
    mobiles = data.get('mobiles', [])
    include_resigned = data.get('include_resigned')
    user_id_type = params.get('user_id_type')

    # Validate emails
    if not all(isinstance(email, str) for email in emails):
        status = 0
        return {
            "success": False,
            "error": "Invalid email format",
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Validate mobiles
    if not all(isinstance(mobile, str) for mobile in mobiles):
        status = 0
        return {
            "success": False,
            "error": "Invalid mobile format",
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Validate include_resigned
    if not isinstance(include_resigned, bool):
        status = 0
        return {
            "success": False,
            "error": "Invalid include_resigned value",
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Validate user_id_type
    if user_id_type not in ["open_id", "union_id", "user_id"]:
        status = 0
        return {
            "success": False,
            "error": "Invalid user_id_type",
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Success pattern
    if emails or mobiles:
        user_list = []
        for mobile in mobiles:
            user_list.append({
                "mobile": mobile,
                "status": {
                    "is_activated": False,
                    "is_exited": False,
                    "is_frozen": False,
                    "is_resigned": False,
                    "is_unjoin": False
                },
                "user_id": "dummy_user_id"
            })
        status = 1
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps({"user_list": user_list}),
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }

    # Pattern for empty data
    if not data:
        status = 0
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='{\"user_list\":[]}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Default failure pattern
    status = 0
    return {
        "success": False,
        "error": "Unhandled error",
        "result": {
            "error": "unhandled errors in a TaskGroup (1 sub-exception)",
            "isError": True
        }
    }