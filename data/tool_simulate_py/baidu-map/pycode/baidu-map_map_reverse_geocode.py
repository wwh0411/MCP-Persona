def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)

    # Validate latitude and longitude
    latitude = parameters_used.get('data', {}).get('latitude')
    longitude = parameters_used.get('data', {}).get('longitude')

    if latitude is None or longitude is None:
        status = 0  # Failed response: missing required fields
        return {
            "parameters_used": {
                "data": parameters_used.get('data', {})
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Reverse geocoding failed: APP 服务被禁用', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    elif not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
        status = 0  # Failed response: invalid latitude or longitude format
        return {
            "parameters_used": {
                "data": parameters_used.get('data', {})
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Reverse geocoding failed: APP 服务被禁用', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    elif not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
        status = 0  # Failed response: latitude or longitude out of range
        return {
            "parameters_used": {
                "data": parameters_used.get('data', {})
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Reverse geocoding failed: APP 服务被禁用', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    else:
        status = 1  # Success response: valid latitude and longitude
        return {
            "parameters_used": {
                "data": parameters_used.get('data', {})
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='{\\n  \"place_id\": \"example_place_id\",\\n  \"location\": {\\n    \"lng\": longitude,\\n    \"lat\": latitude\\n  },\\n  \"formatted_address\": \"example_address\",\\n  \"formatted_address_poi\": \"example_poi\",\\n  \"business\": \"example_business\",\\n  \"business_info\": [],\\n  \"addressComponent\": {\\n    \"country\": \"中国\",\\n    \"country_code\": 0,\\n    \"region_code_iso\": \"CHN\",\\n    \"country_code_iso\": \"CHN\",\\n    \"country_code_iso2\": \"CN\",\\n    \"province\": \"example_province\",\\n    \"city\": \"example_city\",\\n    \"city_level\": 2,\\n    \"district\": \"example_district\",\\n    \"town\": \"example_town\",\\n    \"town_code\": \"example_town_code\",\\n    \"distance\": \"\",\\n    \"direction\": \"\",\\n    \"adcode\": \"example_adcode\",\\n    \"street\": \"example_street\",\\n    \"street_number\": \"\"\\n  },\\n  \"edz\": {\\n    \"name\": \"\"\\n  },\\n  \"pois\": [],\\n  \"roads\": [],\\n  \"poiRegions\": [],\\n  \"sematic_description\": \"example_description\",\\n  \"cityCode\": example_cityCode\\n}', annotations=None, meta=None)"
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }