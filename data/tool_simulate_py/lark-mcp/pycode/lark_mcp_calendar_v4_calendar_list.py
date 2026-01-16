from pathlib import Path
import json
from dynamic_context_handler import load_context, save_context, get_entity_by_path, list_entities_by_path, create_entity_by_path, update_entity_by_path, delete_entity_by_path

def analyze_response_patterns(parameters_used):
    # 1. Basic input format validation (types, required fields, etc.)
    if not isinstance(parameters_used, dict):
        return {"success": False, "error": "Invalid input: parameters_used must be a dict", "result": None}
    allowed_top_keys = {"params", "useUAT"}
    unexpected_top_keys = [k for k in parameters_used.keys() if k not in allowed_top_keys]
    if unexpected_top_keys:
        return {"success": False, "error": f"Unexpected field(s) at top level: {', '.join(unexpected_top_keys)}", "result": None}

    params = parameters_used.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return {"success": False, "error": "Invalid input: params must be an object", "result": None}
    allowed_param_keys = {"page_size", "page_token", "sync_token"}
    unexpected_param_keys = [k for k in params.keys() if k not in allowed_param_keys]
    if unexpected_param_keys:
        return {"success": False, "error": f"Unexpected field(s) in params: {', '.join(unexpected_param_keys)}", "result": None}

    use_uat = parameters_used.get("useUAT")
    if use_uat is not None and not isinstance(use_uat, bool):
        return {"success": False, "error": "Invalid input: useUAT must be a boolean", "result": None}

    page_size = params.get("page_size")
    if page_size is not None and not isinstance(page_size, (int, float)):
        return {"success": False, "error": "Invalid input: page_size must be a number", "result": None}
    if page_size is None:
        page_size_int = 20
    else:
        try:
            page_size_int = int(page_size)
        except Exception:
            return {"success": False, "error": "Invalid input: page_size must be convertible to an integer", "result": None}
        if page_size_int <= 0:
            return {"success": False, "error": "Invalid input: page_size must be greater than 0", "result": None}
    # Cap page_size to a reasonable max to avoid excessive slicing
    if page_size_int > 10000:
        page_size_int = 10000

    page_token = params.get("page_token")
    if page_token is not None and not isinstance(page_token, str):
        return {"success": False, "error": "Invalid input: page_token must be a string", "result": None}
    sync_token_in = params.get("sync_token")
    if sync_token_in is not None and not isinstance(sync_token_in, str):
        return {"success": False, "error": "Invalid input: sync_token must be a string", "result": None}

    # Interpret page_token as a numeric start index
    start_index = 0
    if page_token is not None:
        token_str = page_token.strip()
        if token_str == "":
            start_index = 0
        else:
            try:
                start_index = int(token_str)
            except Exception:
                return {"success": False, "error": "Invalid input: page_token must be a numeric string representing the start index", "result": None}
            if start_index < 0:
                start_index = 0

    # 2. Load context (Dict type, not List)
    context_file_path = Path(__file__).parent.parent / "context.json"
    context_data = load_context(context_file_path)
    if not isinstance(context_data, dict):
        return {"success": False, "error": "Context data is invalid: expected a dictionary", "result": None}

    # 3. Validate entity references exist in context (CRITICAL!)
    # For calendar list, there are no filter-specific entity references to validate.
    # We ensure the calendars path is listable.
    try:
        all_calendars = list_entities_by_path(context_data, "calendars", {}, 10000)
    except Exception:
        all_calendars = []
    if not isinstance(all_calendars, list):
        all_calendars = []

    # 4. Perform operation (list) using path-based functions
    total_count = len(all_calendars)
    if start_index > total_count:
        sliced_calendars = []
        has_more = False
        next_page_token = ""
    else:
        end_index = start_index + page_size_int
        sliced_calendars = all_calendars[start_index:end_index]
        has_more = end_index < total_count
        next_page_token = str(end_index) if has_more else ""

    # Generate sync token when there are no more pages
    sync_token_out = ""
    if not has_more:
        try:
            id_list = [str(c.get("calendar_id", "")) for c in all_calendars]
            token_basis = {"ids": id_list, "count": total_count}
            sync_token_out = "st_" + str(abs(hash(json.dumps(token_basis, sort_keys=True))))
        except Exception:
            sync_token_out = "st_" + str(total_count)

    result_payload = {
        "calendar_list": sliced_calendars,
        "has_more": has_more,
        "page_token": next_page_token,
        "sync_token": sync_token_out
    }

    # 5. Save context if modified (not applicable for list)

    # 6. Format and return response
    wrapped_result = {
        "meta": None,
        "content": [
            {
                "type": "text",
                "text": json.dumps(result_payload)
            }
        ],
        "isError": False
    }
    return {"success": True, "error": None, "result": wrapped_result}