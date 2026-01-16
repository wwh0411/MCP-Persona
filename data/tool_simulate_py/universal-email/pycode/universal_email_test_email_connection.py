def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)
    test_type = parameters_used.get('data', {}).get('testType')

    # Error pattern: Invalid testType value
    if test_type not in ["smtp", "imap", "both", None]:
        status = 0  # Failed response: invalid testType
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Success pattern: Valid testType value
    if test_type == "smtp":
        status = 1  # Success response: SMTP test
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='✅ SMTP服务器连接测试成功！', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }
    elif test_type == "imap":
        status = 1  # Success response: IMAP test
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='✅ IMAP服务器连接测试成功！', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }
    elif test_type is None or test_type == "both":
        status = 1  # Success response: Both tests
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='✅ SMTP服务器连接测试成功！\\n✅ IMAP服务器连接测试成功！', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }