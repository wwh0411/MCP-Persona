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
    district_id = data.get('districtId')
    location = data.get('location')

    # Error pattern: Missing both districtId and location
    if not district_id and not location:
        status = 0  # Failed response: missing required fields
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Weather searth failed: district_id和location字段必填其一', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Error pattern: Invalid location format
    elif location and not isinstance(location, str):
        status = 0  # Failed response: invalid location format
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Weather searth failed: 请求参数格式错误:location', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Error pattern: Invalid location value
    elif location and location == "999,999":
        status = 0  # Failed response: invalid location value
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Weather searth failed: 查询的经纬度值范围无效', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Success pattern: Valid districtId or location
    else:
        status = 1  # Success response: valid input
        # Simulate a successful response structure
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='{...}', annotations=None, meta=None)",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }