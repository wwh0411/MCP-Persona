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
    query = data.get('query')
    region = data.get('region')
    bounds = data.get('bounds')
    location = data.get('location')

    # Validation rules
    if not query:
        status = 0  # Failed response: missing required field 'query'
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Place search failed: Parameter Invalid', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    if region and not isinstance(region, str):
        status = 0  # Failed response: invalid 'region' type
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Place search failed: Permission Denied', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    if bounds and not isinstance(bounds, str):
        status = 0  # Failed response: invalid 'bounds' format
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Place search failed: Permission Denied', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    if location:
        try:
            lat, lng = map(float, location.split(','))
            if not (-90 <= lat <= 90 and -180 <= lng <= 180):
                raise ValueError
        except (ValueError, TypeError):
            status = 0  # Failed response: invalid 'location' format
            return {
                "success": False,
                "error": None,
                "result": "meta=None content=[TextContent(type='text', text='Place search failed: Permission Denied', annotations=None, meta=None)] structuredContent=None isError=True"
            }

    # Success pattern
    status = 1  # Success response
    return {
        "parameters_used": {
            "data": data
        },
        "success": True,
        "error": None,
        "result": {
            "meta": None,
            "content": [
                {
                    "type": "text",
                    "text": "extContent(type='text', text='{\\n  \"result_type\": \"poi_type\",\\n  \"query_type\": \"general\",\\n  \"results\": []\\n}', annotations=None, meta=None)] structure",
                    "annotations": None,
                    "meta": None
                }
            ],
            "structuredContent": None,
            "isError": False
        }
    }