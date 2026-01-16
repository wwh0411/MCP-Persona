def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)
    url = parameters_used.get('data', {}).get('url')

    # Error pattern: Missing required field 'url'
    if url is None:
        status = 0  # Failed response: missing required field
        return {
            "parameters_used": {
                "data": {}
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='Error executing tool get_subtitles: 1 validation error for get_subtitlesArguments\\nurl\\n  Field required [type=missing, input_value={}, input_type=dict]\\n    For further information visit https://errors.pydantic.dev/2.12/v/missing', annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Error pattern: Invalid URL format
    elif not isinstance(url, str) or not url.startswith("https://www.bilibili.com/video/"):
        status = 0  # Failed response: invalid URL format
        return {
            "parameters_used": {
                "data": {
                    "url": url
                }
            },
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text='错误: 无法从 URL 提取 BV 号: not_a_valid_url', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Success pattern: Valid URL with no subtitles
    else:
        status = 1  # Success response: valid URL
        return {
            "parameters_used": {
                "data": {
                    "url": url
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='该视频没有字幕', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }