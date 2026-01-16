def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)

    # Extract input data
    data = parameters_used.get('data', {})
    cli_command = data.get('cli_command')
    max_results = data.get('max_results')

    # Pattern 1: Missing required field 'cli_command'
    if not cli_command:
        status = 0  # Failed response: missing required field
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"1 validation error for call[call_aws]\\ncli_command\\n  Missing required argument [type=missing_argument, input_value={'ctx': Context()}, input_type=dict]\\n    For further information visit https://errors.pydantic.dev/2.12/v/missing_argument\", annotations=None, meta=None)] structuredContent=None isError=True"
        }

    # Pattern 2: Invalid 'max_results' type (should be integer or null)
    if max_results is not None and not isinstance(max_results, int):
        status = 0  # Failed response: invalid 'max_results' type
        return {
            "success": False,
            "error": None,
            "result": "meta=None content=[TextContent(type='text', text=\"1 validation error for call[call_aws]\\nmax_results\\n  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='{}', input_type=str]\\n    For further information visit https://errors.pydantic.dev/2.12/v/int_parsing\", annotations=None, meta=None)] structuredContent=None isError=True".format(max_results)
        }

    # Pattern 3: Successful response with no error
    if cli_command.startswith("aws ec2 describe-instances") or cli_command.startswith("aws lambda list-functions") or cli_command.startswith("aws cloudwatch put-metric-alarm"):
        status = 1  # Success response
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='{\"response\":{\"error\":null,\"status_code\":200,\"error_code\":null,\"pagination_token\":null,\"json\":\"{...}\"},\"metadata\":{\"service\":\"...\",\"service_full_name\":\"...\",\"operation\":\"...\",\"region_name\":\"...\"},\"validation_failures\":null,\"missing_context_failures\":null,\"failed_constraints\":[]}', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": {
                    "result": {
                        "response": {
                            "error": None,
                            "status_code": 200,
                            "error_code": None,
                            "pagination_token": None,
                            "json": "{...}"
                        },
                        "metadata": {
                            "service": "...",
                            "service_full_name": "...",
                            "operation": "...",
                            "region_name": "..."
                        },
                        "validation_failures": None,
                        "missing_context_failures": None,
                        "failed_constraints": []
                    }
                },
                "isError": False
            }
        }

    # Pattern 4: Error response with specific error message
    if cli_command.startswith("aws s3 mb") or cli_command.startswith("aws s3api put-bucket-encryption") or cli_command.startswith("aws iam list-users") or cli_command.startswith("aws ec2 create-security-group"):
        status = 0  # Failed response
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='{\"response\":{\"error\":\"An error occurred (...) when calling the ... operation: ...\",\"status_code\":...,\"error_code\":\"...\",\"pagination_token\":null,\"json\":null},\"metadata\":{\"service\":\"...\",\"service_full_name\":\"...\",\"operation\":\"...\",\"region_name\":\"...\"},\"validation_failures\":null,\"missing_context_failures\":null,\"failed_constraints\":[]}', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": {
                    "result": {
                        "response": {
                            "error": "An error occurred (...) when calling the ... operation: ...",
                            "status_code": ...,
                            "error_code": "...",
                            "pagination_token": None,
                            "json": None
                        },
                        "metadata": {
                            "service": "...",
                            "service_full_name": "...",
                            "operation": "...",
                            "region_name": "..."
                        },
                        "validation_failures": None,
                        "missing_context_failures": None,
                        "failed_constraints": []
                    }
                },
                "isError": False
            }
        }

    # Pattern 5: Successful response with empty content
    if cli_command.startswith("aws s3 ls"):
        status = 1  # Success response
        return {
            "parameters_used": parameters_used,
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "extContent(type='text', text='{\"response\":\"\",\"error\":\"\"}', annotations=None, meta=None)] structure",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": {
                    "result": {
                        "response": "",
                        "error": ""
                    }
                },
                "isError": False
            }
        }

    # Default pattern: Unhandled case
    status = 0  # Failed response
    return {
        "success": False,
        "error": "Unhandled case",
        "result": None
    }