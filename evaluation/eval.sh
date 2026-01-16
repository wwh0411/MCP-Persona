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
BENCH_MAX_TOOL_CALLS=20
BENCH_DATA_PATH="benchmark-v1-mini/data/v1-1.json"
BENCH_TOOLS_CONFIG_PATH="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/data/all_tools.json"
BENCH_LOGS_DIR="/data/xiyuanyang/MCP-Persona/benchmark-v1-mini/logs"

###
# System Prompts
###
SYS_PROMPT_DEFAULT="You are a helpful assistant.In the following tasks, you are allowed to use a set of real-world personalized tools to evaluate the completion of personalized tasks. Some tasks involve operations, while others involve search. (1) If the task is operational, call the correct tool with the appropriate parameters to achieve the intended effect. (2) If the task is search-based, then after completing all rounds of dialogue and tool calls, provide the full trace of your search followed by the final answer."

# running scripts
python evaluation/eval.py \
    --model_name "$MODEL_NAME" \
    --bench_data_path "$BENCH_DATA_PATH" \
    --bench_tools_config_path "$BENCH_TOOLS_CONFIG_PATH" \
    --max_workers 5 \
    --api_key $API_KEY \
    --base_url $API_BASE_URL \
    --judge_model gpt-4o

echo ""
echo "✅ 评估完成！详细的日志文件已自动生成到对应的日志目录中。"
echo "📁 生成的文件包括："
echo "   • detailed_evaluation_log_*.jsonl - 包含每个任务的详细评估过程和 LLM-as-a-judge 的中间结果"
echo "   • final_evaluation_report_*.json - 包含完整的评估汇总报告"
echo ""
