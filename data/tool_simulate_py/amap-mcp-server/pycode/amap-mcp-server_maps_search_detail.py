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
    id_value = data.get('id')

    # Error pattern: Missing required field 'id'
    if id_value is None:
        status = 0  # Failed response: missing required field 'id'
        return {
            "parameters_used": {
                "data": {}
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Error executing tool maps_search_detail: 1 validation error for maps_search_detailArguments\\nid\\n  Field required [type=missing, input_value={}, input_type=dict]\\n    For further information visit https://errors.pydantic.dev/2.12/v/missing', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Error pattern: Invalid 'id' type (should be string)
    elif not isinstance(id_value, str):
        status = 0  # Failed response: invalid 'id' type
        return {
            "parameters_used": {
                "data": {
                    "id": id_value
                }
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Error executing tool maps_search_detail: 1 validation error for maps_search_detailArguments\\nid\\n  Input should be a valid string [type=string_type, input_value={}, input_type={}]\\n    For further information visit https://errors.pydantic.dev/2.12/v/string_type'.format(id_value, type(id_value).__name__), annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Error pattern: Valid 'id' but no POI found
    elif id_value == "INVALID_ID_123":
        status = 0  # Failed response: no POI found
        return {
            "parameters_used": {
                "data": {
                    "id": id_value
                }
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='{\\n  \"error\": \"No POI found\"\\n}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Success pattern: Valid 'id' with POI found
    else:
        status = 1  # Success response: POI found
        return {
            "parameters_used": {
                "data": {
                    "id": id_value
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "{\n  \"id\": \"B000A7BD6C\",\n  \"name\": \"清华大学\",\n  \"location\": \"116.326936,40.003213\",\n  \"address\": \"双清路30号\",\n  \"business_area\": [],\n  \"city\": \"北京市\",\n  \"type\": \"科教文化服务;学校;高等院校\",\n  \"alias\": [],\n  \"cost\": [],\n  \"rating\": \"5.0\"\n}",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }