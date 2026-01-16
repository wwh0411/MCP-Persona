def analyze_response_patterns(parameters_used):
    """
    Analyze input parameters and update a block in Notion simulation data.

    Args:
        parameters_used (dict): Input parameters from the tool call
            - block_id (str): The ID of the block to update (required)
            - block (dict): The updated content for the block (required)
            - format (str): Response format ('json' or 'markdown')

    Returns:
        dict: Response in the same format as the real Notion API
    """
    import json
    import uuid
    import re
    import os
    global status

    # Extract data from parameters
    data = parameters_used.get('data', {})
    block_id = data.get('block_id')
    block_data = data.get('block')
    format_type = data.get('format', 'markdown')

    # Define file paths
    blocks_file = '/data/wenhaowang/MCP-Persona/data/context_simulate_2/notion/recipe/blocks.jsonl'
    pages_file = '/data/wenhaowang/MCP-Persona/data/context_simulate_2/notion/recipe/pages.jsonl'

    # Error pattern: block_id and block are not provided
    if block_id is None and block_data is None:
        status = 0
        error_response = {
            "error": "Missing required arguments: block_id and block"
        }
        error_text = json.dumps(error_response)
        error_text_escaped = error_text.replace('\\', '\\\\').replace("'", "\\'")
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": f"meta=None content=[TextContent(type='text', text='{error_text_escaped}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Error pattern: block_id is not provided
    if block_id is None:
        status = 0
        error_response = {
            "error": "Missing required argument: block_id"
        }
        error_text = json.dumps(error_response)
        error_text_escaped = error_text.replace('\\', '\\\\').replace("'", "\\'")
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": f"meta=None content=[TextContent(type='text', text='{error_text_escaped}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Error pattern: block is not provided
    if block_data is None:
        status = 0
        error_response = {
            "error": "Missing required argument: block"
        }
        error_text = json.dumps(error_response)
        error_text_escaped = error_text.replace('\\', '\\\\').replace("'", "\\'")
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": f"meta=None content=[TextContent(type='text', text='{error_text_escaped}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Error pattern: block_id format is invalid (not a valid UUID)
    uuid_pattern = r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
    if not isinstance(block_id, str) or not re.match(uuid_pattern, block_id):
        status = 0
        error_response = {
            "object": "error",
            "status": 400,
            "code": "validation_error",
            "message": f"path failed validation: path.block_id should be a valid uuid, instead was `\"{block_id}\"`.",
            "request_id": str(uuid.uuid4())
        }
        error_text = json.dumps(error_response)
        error_text_escaped = error_text.replace('\\', '\\\\').replace("'", "\\'")
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": f"meta=None content=[TextContent(type='text', text='{error_text_escaped}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Load all blocks and find the target block
    blocks_dict = {}
    blocks_list = []
    target_block = None
    parent_page_id = None

    if os.path.exists(blocks_file):
        with open(blocks_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    block = json.loads(line)
                    blocks_dict[block['block_id']] = block
                    blocks_list.append(block)
                    if block['block_id'] == block_id:
                        target_block = block

    # Find which page contains this block
    pages_dict = {}
    if os.path.exists(pages_file):
        with open(pages_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    page_data = json.loads(line)
                    pages_dict[page_data['page_id']] = page_data
                    if 'blocks' in page_data and block_id in page_data['blocks']:
                        parent_page_id = page_data['page_id']

    # Error pattern: block_id not found
    if target_block is None:
        status = 0
        error_response = {
            "object": "error",
            "status": 404,
            "code": "object_not_found",
            "message": f"Could not find block with ID: {block_id}. Make sure the relevant pages and databases are shared with your integration.",
            "request_id": str(uuid.uuid4())
        }
        error_text = json.dumps(error_response)
        error_text_escaped = error_text.replace('\\', '\\\\').replace("'", "\\'")
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": f"meta=None content=[TextContent(type='text', text='{error_text_escaped}', annotations=None, meta=None)] structuredContent=None isError=False"
        }

    # Error pattern: block is archived (can't edit archived blocks)
    # Check if block was previously deleted (we track this by checking if it's in deleted_blocks list)
    # For simplicity, we'll assume any block in blocks.jsonl is not archived
    # In a real system, you'd check archived/in_trash flags

    # Extract updated content from block_data
    block_type = block_data.get('type', target_block.get('type', 'paragraph'))
    new_content = None

    # Extract content based on block type
    if block_type == 'paragraph' and 'paragraph' in block_data:
        rich_text = block_data['paragraph'].get('rich_text', [])
        if rich_text and len(rich_text) > 0:
            new_content = rich_text[0].get('text', {}).get('content', '')
    elif block_type == 'heading_1' and 'heading_1' in block_data:
        rich_text = block_data['heading_1'].get('rich_text', [])
        if rich_text and len(rich_text) > 0:
            new_content = rich_text[0].get('text', {}).get('content', '')
    elif block_type == 'heading_2' and 'heading_2' in block_data:
        rich_text = block_data['heading_2'].get('rich_text', [])
        if rich_text and len(rich_text) > 0:
            new_content = rich_text[0].get('text', {}).get('content', '')
    elif block_type in ['bulleted_list_item', 'numbered_list_item'] and block_type in block_data:
        rich_text = block_data[block_type].get('rich_text', [])
        if rich_text and len(rich_text) > 0:
            new_content = rich_text[0].get('text', {}).get('content', '')

    # Perform update: modify the block in blocks.jsonl
    status = 1

    # Update the target block with new content
    if new_content is not None:
        target_block['content'] = new_content
    target_block['type'] = block_type

    # Rewrite blocks.jsonl with updated block
    if os.path.exists(blocks_file):
        with open(blocks_file, 'w', encoding='utf-8') as f:
            for block in blocks_list:
                if block['block_id'] == block_id:
                    block = target_block
                f.write(json.dumps(block, ensure_ascii=False) + '\n')

    # Validate format enum
    if format_type not in ['json', 'markdown']:
        format_type = 'markdown'

    # Get current timestamp
    from datetime import datetime
    current_time = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.000Z')

    # Build response
    if format_type == 'json':
        # Build JSON format response matching Notion API structure
        content = target_block.get('content', '')

        # Base block structure
        notion_block = {
            "object": "block",
            "id": block_id,
            "parent": {
                "type": "page_id",
                "page_id": parent_page_id if parent_page_id else ""
            },
            "created_time": "2025-10-30T06:04:00.000Z",
            "last_edited_time": current_time,
            "created_by": {
                "object": "user",
                "id": "29cd872b-594c-8172-b723-0002706e35a6"
            },
            "last_edited_by": {
                "object": "user",
                "id": "9cc4dcba-69ba-4878-82a4-5cf434afcb98"
            },
            "has_children": False,
            "archived": False,
            "in_trash": False,
            "type": block_type
        }

        # Build type-specific content
        if block_type == 'paragraph':
            notion_block[block_type] = {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": content,
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italic": False,
                            "strikethrough": False,
                            "underline": False,
                            "code": False,
                            "color": "default"
                        },
                        "plain_text": content,
                        "href": None
                    }
                ] if content else [],
                "color": "default"
            }
        elif block_type == 'heading_1':
            notion_block[block_type] = {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": content,
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italic": False,
                            "strikethrough": False,
                            "underline": False,
                            "code": False,
                            "color": "default"
                        },
                        "plain_text": content,
                        "href": None
                    }
                ],
                "is_toggleable": False,
                "color": "default"
            }
        elif block_type == 'heading_2':
            notion_block[block_type] = {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": content,
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italic": False,
                            "strikethrough": False,
                            "underline": False,
                            "code": False,
                            "color": "default"
                        },
                        "plain_text": content,
                        "href": None
                    }
                ],
                "is_toggleable": False,
                "color": "default"
            }
        elif block_type in ['bulleted_list_item', 'numbered_list_item']:
            notion_block[block_type] = {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": content,
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italic": False,
                            "strikethrough": False,
                            "underline": False,
                            "code": False,
                            "color": "default"
                        },
                        "plain_text": content,
                        "href": None
                    }
                ],
                "color": "default"
            }
        else:
            # Unsupported or unknown type
            notion_block["type"] = "unsupported"
            notion_block["unsupported"] = {}

        notion_block["request_id"] = str(uuid.uuid4())
        result_text = json.dumps(notion_block, indent=2)

    else:  # markdown format
        # Build markdown format response for readable display
        content = target_block.get('content', '')

        lines = []
        lines.append(f"# Block Updated Successfully")
        lines.append("")
        lines.append(f"**Block ID:** `{block_id}`")
        lines.append("")
        lines.append(f"**Type:** {block_type}")
        lines.append("")
        lines.append(f"**Status:** Active")
        lines.append("")

        if content:
            lines.append(f"**Content:** {content}")
            lines.append("")

        if parent_page_id:
            lines.append(f"**Parent Page:** `{parent_page_id}`")
            lines.append("")

        lines.append("*This block has been updated with the new content.*")

        result_text = "\n".join(lines)

    return {
        "parameters_used": parameters_used,
        "success": True,
        "error": None,
        "result": {
            "meta": None,
            "content": [
                {
                    "type": "text",
                    "text": result_text,
                    "annotations": None,
                    "meta": None
                }
            ],
            "structuredContent": None,
            "isError": False
        }
    }
