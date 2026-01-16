from pathlib import Path
import json
from dynamic_context_handler import load_context, save_context, get_entity_by_path, list_entities_by_path, create_entity_by_path, update_entity_by_path, delete_entity_by_path

def analyze_response_patterns(parameters_used):
    # 1. Basic input format validation (types, required fields, etc.)
    if parameters_used is None or not isinstance(parameters_used, dict):
        return {"success": False, "error": "parameters_used must be a dictionary", "result": None}

    path_params = parameters_used.get("path", {})
    if not isinstance(path_params, dict):
        return {"success": False, "error": "path must be a dictionary", "result": None}

    calendar_id = path_params.get("calendar_id")
    if not calendar_id or not isinstance(calendar_id, str):
        return {"success": False, "error": "calendar_id is required and must be a string", "result": None}

    data = parameters_used.get("data", {})
    if data is None:
        data = {}
    if not isinstance(data, dict):
        return {"success": False, "error": "data must be a dictionary", "result": None}

    # Helper for time validation
    def validate_time_block(block, name):
        if block is None:
            return None, f"{name} is required"
        if not isinstance(block, dict):
            return None, f"{name} must be an object"
        date_val = block.get("date")
        timestamp_val = block.get("timestamp")
        timezone_val = block.get("timezone")

        if date_val and timestamp_val:
            return None, f"{name} cannot have both 'date' and 'timestamp'"
        if not date_val and not timestamp_val:
            return None, f"{name} must have either 'date' (all-day) or 'timestamp' (specific time)"

        if date_val is not None and not isinstance(date_val, str):
            return None, f"{name}.date must be a string"
        if timestamp_val is not None and not isinstance(timestamp_val, str):
            return None, f"{name}.timestamp must be a string"
        if timezone_val is not None and not isinstance(timezone_val, str):
            return None, f"{name}.timezone must be a string"

        # Apply defaults based on type
        result_block = {}
        if date_val:
            result_block["date"] = date_val
            # All-day events timezone fixed to UTC+0
            result_block["timezone"] = "UTC+0"
        else:
            result_block["timestamp"] = timestamp_val
            result_block["timezone"] = timezone_val if timezone_val else "Asia/Shanghai"
        return result_block, None

    # Optional field validations
    if "summary" in data and data["summary"] is not None and not isinstance(data["summary"], str):
        return {"success": False, "error": "summary must be a string", "result": None}
    if "description" in data and data["description"] is not None and not isinstance(data["description"], str):
        return {"success": False, "error": "description must be a string", "result": None}
    if "need_notification" in data and data["need_notification"] is not None and not isinstance(data["need_notification"], bool):
        return {"success": False, "error": "need_notification must be a boolean", "result": None}

    start_time_raw = data.get("start_time")
    end_time_raw = data.get("end_time")

    start_time_parsed, err = validate_time_block(start_time_raw, "start_time")
    if err:
        return {"success": False, "error": err, "result": None}
    end_time_parsed, err = validate_time_block(end_time_raw, "end_time")
    if err:
        return {"success": False, "error": err, "result": None}

    # Ensure both start and end are of the same type (both all-day or both timed)
    is_all_day_start = "date" in start_time_parsed
    is_all_day_end = "date" in end_time_parsed
    if is_all_day_start != is_all_day_end:
        return {"success": False, "error": "start_time and end_time must both be all-day or both be specific times", "result": None}

    # 2. Load context (Dict type, not List)
    try:
        context_file_path = Path(__file__).parent.parent / "context.json"
        context_data = load_context(context_file_path)
        if not isinstance(context_data, dict):
            return {"success": False, "error": "Context data must be a dictionary", "result": None}
    except Exception as e:
        return {"success": False, "error": f"Failed to load context: {e}", "result": None}

    # 3. Validate entity references exist in context (CRITICAL!)
    # Handle "primary" special case
    resolved_calendar_id = calendar_id
    if calendar_id == "primary":
        try:
            calendars = list_entities_by_path(context_data, "calendars", {}, 10000)
        except Exception as e:
            return {"success": False, "error": f"Failed to list calendars: {e}", "result": None}
        primary_calendars = [c for c in calendars if c.get("type") == "primary" or c.get("is_primary") is True or c.get("primary") is True]
        if not primary_calendars:
            return {"success": False, "error": "No primary calendar found", "result": None}
        resolved_calendar_id = primary_calendars[0].get("calendar_id")
        if not resolved_calendar_id:
            return {"success": False, "error": "Primary calendar is missing calendar_id", "result": None}

    # Verify calendar exists
    try:
        calendar = get_entity_by_path(context_data, "calendars", resolved_calendar_id)
    except Exception as e:
        return {"success": False, "error": f"Failed to access calendar: {e}", "result": None}
    if not calendar:
        return {"success": False, "error": f"Invalid calendar_id: {resolved_calendar_id}", "result": None}

    # 4. Perform operation (create) using path-based functions
    # Build event data
    event_payload = {}
    if "summary" in data:
        event_payload["summary"] = data.get("summary")
    if "description" in data:
        event_payload["description"] = data.get("description")
    event_payload["need_notification"] = data.get("need_notification") if "need_notification" in data else True
    event_payload["start_time"] = start_time_parsed
    event_payload["end_time"] = end_time_parsed
    event_payload["calendar_id"] = resolved_calendar_id

    # Determine/validate event_id
    provided_event_id = data.get("event_id")
    try:
        existing_events = list_entities_by_path(context_data, "calendars[*].events", {}, 10000)
    except Exception as e:
        return {"success": False, "error": f"Failed to enumerate existing events: {e}", "result": None}
    existing_ids = set([e.get("event_id") for e in existing_events if isinstance(e, dict) and e.get("event_id")])

    if provided_event_id:
        if not isinstance(provided_event_id, str):
            return {"success": False, "error": "event_id must be a string if provided", "result": None}
        if provided_event_id in existing_ids:
            return {"success": False, "error": f"event_id already exists: {provided_event_id}", "result": None}
        event_id_to_use = provided_event_id
    else:
        # Auto-generate unique event_id
        base = "evt_"
        counter = len(existing_ids) + 1
        event_id_to_use = f"{base}{counter}"
        while event_id_to_use in existing_ids:
            counter += 1
            event_id_to_use = f"{base}{counter}"

    event_payload["event_id"] = event_id_to_use
    if "status" not in event_payload:
        event_payload["status"] = "confirmed"

    target_path = f"calendars[{resolved_calendar_id}].events"
    try:
        created = create_entity_by_path(context_data, target_path, event_payload, event_id_to_use)
    except Exception as e:
        return {"success": False, "error": f"Failed to create event: {e}", "result": None}

    # 5. Save context if modified
    try:
        save_context(context_file_path, context_data)
    except Exception as e:
        return {"success": False, "error": f"Failed to save context: {e}", "result": None}

    # 6. Format and return response
    result_obj = created if isinstance(created, dict) else event_payload
    response_payload = {
        "meta": None,
        "content": [
            {
                "type": "text",
                "text": json.dumps(result_obj, ensure_ascii=False)
            }
        ],
        "isError": False
    }
    return {"success": True, "error": None, "result": response_payload}