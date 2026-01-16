def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)
    
    # Extract data from parameters
    data = parameters_used.get('data', {})
    uid = data.get('uid')
    scope = data.get('scope', '')

    # Validate 'uid' field
    if not uid or not isinstance(uid, str) or len(uid) < 10 or '_' in uid:
        status = 0  # Failed response: invalid uid
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Place details request failed: Parameter Invalid', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Validate 'scope' field
    if scope not in ['1', '2', '']:
        status = 0  # Failed response: invalid scope
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Place details request failed: Parameter Invalid', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Success pattern: Valid uid and scope
    if scope == '2':
        status = 1  # Success response: detailed information
        return {
            "parameters_used": {
                "data": {
                    "uid": uid,
                    "scope": scope
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": {
                            "meta": None,
                            "content": [
                                {
                                    "type": "text",
                                    "text": "{\n  \"uid\": \"" + uid + "\",\n  \"name\": \"Example Name\",\n  \"location\": {\n    \"lat\": 0.0,\n    \"lng\": 0.0\n  },\n  \"address\": \"Example Address\",\n  \"province\": \"Example Province\",\n  \"city\": \"Example City\",\n  \"area\": \"Example Area\",\n  \"street_id\": \"\",\n  \"detail\": 1,\n  \"detail_info\": {\n    \"classified_poi_tag\": \"Example Tag\",\n    \"tag\": \"Example Tag\",\n    \"navi_location\": {\n      \"lat\": 0.0,\n      \"lng\": 0.0\n    },\n    \"type\": \"example_type\",\n    \"detail_url\": \"http://example.com\",\n    \"price\": \"0.0\",\n    \"overall_rating\": \"0.0\",\n    \"service_rating\": \"0\",\n    \"environment_rating\": \"0\",\n    \"technology_rating\": \"0\",\n    \"image_num\": \"0\",\n    \"comment_num\": \"0\",\n    \"content_tag\": \"Example Content Tag\",\n    \"shop_hours\": \"00:00-00:00\",\n    \"alias\": [\n      \"Example Alias\"\n    ]\n  }\n}",
                                    "annotations": None,
                                    "meta": None
                                }
                            ],
                            "structuredContent": None,
                            "isError": False
                        },
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }
    else:
        status = 1  # Success response: basic information
        return {
            "parameters_used": {
                "data": {
                    "uid": uid,
                    "scope": scope
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": {
                            "meta": None,
                            "content": [
                                {
                                    "type": "text",
                                    "text": "{\n  \"uid\": \"" + uid + "\",\n  \"name\": \"Example Name\",\n  \"location\": {\n    \"lat\": 0.0,\n    \"lng\": 0.0\n  },\n  \"address\": \"Example Address\",\n  \"detail\": 1\n}",
                                    "annotations": None,
                                    "meta": None
                                }
                            ],
                            "structuredContent": None,
                            "isError": False
                        },
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }