from pathlib import Path
import json
from dynamic_context_handler import load_context, save_context, get_entity_by_path, list_entities_by_path, create_entity_by_path, update_entity_by_path, delete_entity_by_path

def analyze_response_patterns(parameters_used):
    # 1. Basic input format validation (types, required fields, etc.)
    if not isinstance(parameters_used, dict):
        return {"success": False, "error": "Input must be a dictionary", "result": None}
    params = parameters_used.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return {"success": False, "error": "params must be an object", "result": None}

    # Validate numeric and string fields
    page_size = params.get("page_size")
    if page_size is not None:
        try:
            page_size = int(page_size)
            if page_size <= 0:
                return {"success": False, "error": "page_size must be a positive integer", "result": None}
        except (TypeError, ValueError):
            return {"success": False, "error": "page_size must be a number", "result": None}
    else:
        page_size = 50  # default page size

    anchor_time_raw = params.get("anchor_time")
    start_time_raw = params.get("start_time")
    end_time_raw = params.get("end_time")
    page_token = params.get("page_token")
    sync_token = params.get("sync_token")

    def parse_unix_ts_str(val, field_name):
        if val is None or val == "":
            return None
        if not isinstance(val, str):
            return {"error": f"{field_name} must be a string representing a Unix timestamp in seconds"}
        try:
            # Allow strings that represent integers
            ts = int(val)
            if ts < 0:
                return {"error": f"{field_name} must be a non-negative Unix timestamp in seconds"}
            return ts
        except ValueError:
            return {"error": f"{field_name} must be a string representing a Unix timestamp in seconds"}

    anchor_time_parsed = parse_unix_ts_str(anchor_time_raw, "anchor_time")
    if isinstance(anchor_time_parsed, dict):
        return {"success": False, "error": anchor_time_parsed["error"], "result": None}
    start_time_parsed = parse_unix_ts_str(start_time_raw, "start_time")
    if isinstance(start_time_parsed, dict):
        return {"success": False, "error": start_time_parsed["error"], "result": None}
    end_time_parsed = parse_unix_ts_str(end_time_raw, "end_time")
    if isinstance(end_time_parsed, dict):
        return {"success": False, "error": end_time_parsed["error"], "result": None}

    # Validate mutual exclusivity rules
    if anchor_time_parsed is not None and (start_time_parsed is not None or end_time_parsed is not None):
        return {"success": False, "error": "anchor_time cannot be used together with start_time or end_time", "result": None}

    if (start_time_parsed is not None) ^ (end_time_parsed is not None):
        return {"success": False, "error": "Both start_time and end_time must be provided together", "result": None}

    if start_time_parsed is not None and end_time_parsed is not None:
        # When using start_time and end_time, they cannot be used with page_token or sync_token
        if page_token:
            return {"success": False, "error": "start_time and end_time cannot be used together with page_token", "result": None}
        if sync_token:
            return {"success": False, "error": "start_time and end_time cannot be used together with sync_token", "result": None}

    # Validate page_token type
    if page_token is not None and not isinstance(page_token, str):
        return {"success": False, "error": "page_token must be a string", "result": None}
    if sync_token is not None and not isinstance(sync_token, str):
        return {"success": False, "error": "sync_token must be a string", "result": None}

    # 2. Load context (Dict type, not List)
    context_file_path = Path(__file__).parent.parent / "context.json"
    context_data = load_context(context_file_path)
    if not isinstance(context_data, dict):
        return {"success": False, "error": "Context data must be a dictionary", "result": None}

    # 3. Validate entity references exist in context (CRITICAL!)
    # Extract calendar_id from path
    path_info = parameters_used.get("path", {})
    if not isinstance(path_info, dict):
        return {"success": False, "error": "path must be an object containing calendar_id", "result": None}

    calendar_id = path_info.get("calendar_id")
    if not calendar_id:
        return {"success": False, "error": "calendar_id is required", "result": None}

    # Handle "primary" special case
    if calendar_id == "primary":
        calendars_all = list_entities_by_path(context_data, "calendars", {}, 10000)
        primary_calendars = [c for c in calendars_all if c.get("type") == "primary"]
        if not primary_calendars:
            return {"success": False, "error": "No primary calendar found", "result": None}
        calendar_id = primary_calendars[0].get("calendar_id")

    # Verify calendar exists
    calendar = get_entity_by_path(context_data, "calendars", calendar_id)
    if not calendar:
        return {"success": False, "error": f"Invalid calendar_id: {calendar_id}", "result": None}

    # 4. Perform operation (list) using path-based functions
    # Retrieve all events for pagination processing
    all_events = list_entities_by_path(context_data, f"calendars[{calendar_id}].events", {}, 10000)
    if not isinstance(all_events, list):
        all_events = []

    def safe_int(val, default=0):
        try:
            return int(val)
        except Exception:
            return default

    # Apply filters based on anchor_time or start/end time
    filtered_events = []

    # Helper to determine if event is recurring
    def is_recurring(event):
        return bool(event.get("is_recurring") or event.get("recurrence") or event.get("rrule") or event.get("recurrence_rule"))

    # Extract original_time from exceptional event id "{uid}_{original_time}"
    def get_exception_original_time(event_id):
        if isinstance(event_id, str) and "_" in event_id:
            parts = event_id.split("_")
            try:
                return int(parts[-1])
            except Exception:
                return None
        return None

    if anchor_time_parsed is not None:
        at = anchor_time_parsed
        for ev in all_events:
            ev_id = ev.get("event_id")
            ev_end = safe_int(ev.get("end_time"), 0)
            if is_recurring(ev):
                # Include all recurring events
                filtered_events.append(ev)
            else:
                orig_time = get_exception_original_time(ev_id)
                if orig_time is not None:
                    # Exceptional event: include if original_time >= anchor_time OR end_time >= anchor_time
                    if (orig_time is not None and orig_time >= at) or (ev_end >= at):
                        filtered_events.append(ev)
                else:
                    # Single event: include if end_time >= anchor_time
                    if ev_end >= at:
                        filtered_events.append(ev)
    elif start_time_parsed is not None and end_time_parsed is not None:
        st = start_time_parsed
        et = end_time_parsed
        # Include events that overlap the given time range: start < end_time_range AND end >= start_time_range
        for ev in all_events:
            ev_start = safe_int(ev.get("start_time"), 0)
            ev_end = safe_int(ev.get("end_time"), 0)
            # Overlap check
            if (ev_start < et) and (ev_end >= st):
                filtered_events.append(ev)
    else:
        # No time-based filter, include all
        filtered_events = list(all_events)

    # Pagination logic
    result_payload = {}
    if start_time_parsed is not None and end_time_parsed is not None:
        # This method can only return data once and cannot be paginated.
        sliced = filtered_events[:page_size]
        result_payload = {
            "events": sliced,
            "has_more": False,
            "page_token": "",
        }
        # No sync_token in this mode
    else:
        # Normal pagination with page_token
        offset = 0
        if page_token:
            try:
                # Interpret page_token as numeric offset
                offset = int(page_token)
                if offset < 0:
                    return {"success": False, "error": "page_token must represent a non-negative offset", "result": None}
            except ValueError:
                return {"success": False, "error": "Invalid page_token format", "result": None}
        end_index = offset + page_size
        sliced = filtered_events[offset:end_index]
        has_more = end_index < len(filtered_events)
        next_page_token = str(end_index) if has_more else ""
        result_payload = {
            "events": sliced,
            "has_more": has_more,
            "page_token": next_page_token,
        }
        if not has_more:
            # When the paging query ends (page_token return value is empty), return sync_token
            # Generate a simple sync token
            result_payload["sync_token"] = f"st_{calendar_id}_{len(filtered_events)}"

    # 5. Save context if modified (not applicable for list operations)

    # 6. Format and return response
    return {
        "success": True,
        "error": None,
        "result": {
            "meta": None,
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result_payload),
                }
            ],
            "isError": False
        }
    }