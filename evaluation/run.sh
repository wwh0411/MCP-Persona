#!/usr/bin/env bash

###
# API 配置
###
API_BASE_URL="http://152.53.53.64:3000/v1"
API_KEY="sk-v7I66FctEyK0MD79V874Mt3QWd1qWv6aPVglcGJbbN29WNjZ"
MODEL_NAME="gpt-5"

###
# Benchmark 配置
###
BENCH_MAX_TOOL_CALLS=10
# BENCH_DATA_PATH="benchmark-v1-mini/data/v1-1.json"
BENCH_DATA_PATH="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/data/feishu_query.json"


###
# Tools 配置
###
TOOL_INFOMATION_SEEKING_PATHS="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/v1.2_data_pool/v1.2_info_pool.json"
TOOL_PERSONAL_FILE_PATHS="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/v1.2_data_pool/v1.2_local_pool.json"
TOOL_PERSONAL_CHAT_PATHS="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/v1.2_data_pool/v1.2_chat_pool.json"
TOOL_CONFIG_PATH="data/tool_config.json"

# running scripts
python evaluation/main.py \
    --model_name "$MODEL_NAME" \
    --api_key "$API_KEY" \
    --base_url "$API_BASE_URL" \
    --max_tool_calls "$BENCH_MAX_TOOL_CALLS" \
    --max_workers 5 \
    --bench_data_path "$BENCH_DATA_PATH" \
    --tool_information_seeking_path "$TOOL_INFOMATION_SEEKING_PATHS" \
    --tool_personal_file_path "$TOOL_PERSONAL_FILE_PATHS" \
    --tool_personal_chat_path "$TOOL_PERSONAL_CHAT_PATHS" \
    --tool_config_path "$TOOL_CONFIG_PATH" \



