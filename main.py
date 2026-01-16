import json
import os
import argparse
import sys
import asyncio
import threading
from typing import Dict
from logger_pool import LoggerPool
from datetime import datetime
from tqdm import tqdm
from evaluation.model_forwards import forward
from concurrent.futures import ThreadPoolExecutor, as_completed


from evaluation.real_tool_caller import ToolCaller

SYS_PROMPT = """You are a helpful assistant.In the following tasks, you are allowed to use a set of real-world personalized tools to evaluate the completion of personalized tasks. Some tasks involve operations, while others involve search. (1) If the task is operational, call the correct tool with the appropriate parameters to achieve the intended effect. (2) If the task is search-based, then after completing all rounds of dialogue and tool calls, provide the full trace of your search followed by the final answer."""
jsonl_lock = threading.Lock()


def process_query(
    query_data: dict, logger_pool: LoggerPool, config: Dict, real_tool_caller=None
):
    """处理单个查询任务。

    Args:
        query_data: 包含任务数据的字典
        logger_pool: 共享的日志池实例
        config: 配置字典
        real_tool_caller: 真实工具调用器实例

    Returns:
        处理后的任务结果
    """
    task_id = str(query_data.get("id", "unknown"))

    # 如果没有提供 real_tool_caller，则加载工具函数
    if real_tool_caller is None:
        tools, tool_functions, real_tool_caller = load_tool_functions(config)
    else:
        # 使用提供的 real_tool_caller，只加载工具定义
        tools, tool_functions, _ = load_tool_functions(config)

    # 模型前向传播
    items = forward(
        user_prompt=query_data["final_instructions"],
        tools=tools,
        model_name=config["model_name"],
        system_prompt=SYS_PROMPT,
        tool_functions=tool_functions,
        max_tool_calls=20,
        item=query_data,
        logger_pool=logger_pool,
        task_id=task_id,
        config=config,
    )

    return items


def run_concurrent(
    original_data, logger_pool, exp_name, max_workers=16, config: Dict = None
):
    output_dir = f"logs/{exp_name}"
    os.makedirs(output_dir, exist_ok=True)

    jsonl_path = os.path.join(output_dir, "results.jsonl")

    # 预先加载真实工具调用器（在并发开始前）
    tools, tool_functions, real_tool_caller = load_tool_functions(config)

    # 异步初始化真实工具连接
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(real_tool_caller._ensure_real_tools_loaded())
        print("真实工具调用器初始化完成")
    except Exception as e:
        print(f"真实工具调用器初始化失败，将使用模拟工具: {e}")
    finally:
        loop.close()

    futures = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for query_data in original_data:
            futures.append(
                executor.submit(
                    process_query, query_data, logger_pool, config, real_tool_caller
                )
            )

        for fut, query_data in tqdm(
            zip(futures, original_data), total=len(original_data)
        ):
            result = fut.result()

            record = {
                "id": query_data.get("id", "unknown"),
                "query": query_data,
                "result": result,
            }

            # 写入 JSONL（并发安全）
            with jsonl_lock:
                with open(jsonl_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_tool_functions(config: Dict):
    """
    从 JSON 文件加载工具定义并创建工具函数映射。

    Args:
        config: 配置字典，包含工具路径信息

    Returns:
        tuple: (tools, tool_functions, real_tool_caller) 工具定义列表、工具函数映射字典和真实工具调用器
    """
    info_tools_path = config["tool_information_seeking_path"]
    chat_tools_path = config["tool_personal_chat_path"]
    file_tools_path = config["tool_personal_file_path"]

    # 加载三类工具数据
    all_tools = {}

    for tool_type, tool_path in [
        ("information", info_tools_path),
        ("chat", chat_tools_path),
        ("file", file_tools_path),
    ]:
        if os.path.exists(tool_path):
            with open(tool_path, "r", encoding="utf-8") as f:
                tools_data = json.load(f)

            # 处理不同的 JSON 格式并合并到 all_tools
            if isinstance(tools_data, dict):
                # all_tools.json 格式: {tool_key: tool_info}
                for key, info in tools_data.items():
                    all_tools[f"{tool_type}:{key}"] = info
            elif isinstance(tools_data, list):
                # lark-mcp.json 格式: [tool_info, ...]
                for tool in tools_data:
                    if isinstance(tool, dict) and "name" in tool:
                        all_tools[f"{tool_type}:{tool['name']}"] = tool
            else:
                raise ValueError(
                    f"不支持的工具配置格式: {type(tools_data)} in {tool_path}"
                )

    tools_list = [(key, info) for key, info in all_tools.items()]

    # 初始化真实工具调用器
    tool_config_path = config.get(
        "tool_config_path", "data/tool_config.json"
    )
    real_tool_caller = ToolCaller(tool_config_path)

    # 将 JSON 格式的工具转换为 OpenAI 格式
    tools = []
    tool_functions = {}

    for tool_key, tool_info in tools_list:
        # 处理不同的参数格式
        if "parameters" in tool_info:
            # lark-mcp.json 格式
            parameters = tool_info["parameters"]
        elif "input_schema" in tool_info:
            # all_tools.json 格式
            parameters = tool_info["input_schema"]
        else:
            # 如果没有参数定义，创建空的 object schema
            parameters = {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            }

        # 确保参数格式符合 OpenAI 要求
        if parameters.get("type") == "object":
            if "properties" not in parameters:
                parameters["properties"] = {}
            if "required" not in parameters:
                parameters["required"] = []
            if "additionalProperties" not in parameters:
                parameters["additionalProperties"] = False

        tool = {
            "type": "function",
            "function": {
                "name": tool_info["name"],
                "description": tool_info["description"],
                "parameters": parameters,
            },
        }
        tools.append(tool)

        # 创建工具函数映射 - 支持真实调用和模拟调用
        def make_tool_function(tool_key, tool_name):
            def tool_function(**kwargs):
                try:
                    # 异步调用工具（真实或模拟）
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        # 使用 RealToolCaller 的智能调用逻辑
                        result = loop.run_until_complete(
                            real_tool_caller.call_tool(tool_key, kwargs)
                        )
                        return result
                    finally:
                        loop.close()
                except Exception as e:
                    return f"Error calling {tool_name}: {str(e)}"

            return tool_function

        tool_functions[tool_info["name"]] = make_tool_function(
            tool_key, tool_info["name"]
        )

    return tools, tool_functions, real_tool_caller


def main(config: dict):
    time_stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    model_name = config["model_name"]
    api_key = config["api_key"]
    base_url = config["base_url"]
    max_tool_calls = config["max_tool_calls"]

    # loading data path
    # todo add different domain data paths
    data_path = config["bench_data_path"]
    with open(data_path, "r", encoding="utf-8") as file:
        original_data = json.load(file)
    print(f"The length of the query data: {len(original_data)}")

    # 创建实验日志池
    os.makedirs(f"logs/{model_name}", exist_ok=True)
    exp_name = f"{model_name}/{time_stamp}"
    logger_pool = LoggerPool(exp_name=exp_name)

    # 调用模型 处理查询任务
    run_concurrent(
        original_data=original_data,
        logger_pool=logger_pool,
        exp_name=exp_name,
        max_workers=config["max_workers"],
        config=config,
    )

    # 生成实验摘要
    experiment_summary = logger_pool.get_experiment_summary()
    summary_path = os.path.join(
        "logs",
        exp_name,
        "experiment_summary.json",
    )
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(experiment_summary, f, indent=2, ensure_ascii=False)
    print(f"\n实验完成！日志保存在: {logger_pool.exp_dir}")
    print(f"实验摘要: {summary_path}")
    print(f"处理任务数: {experiment_summary['total_tasks_processed']}")
    print(f"总搜索工具调用: {experiment_summary['global_stats']['search_tool_calls']}")
    print(f"总操作工具调用: {experiment_summary['global_stats']['operate_tool_calls']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    # API config
    parser.add_argument("--model_name", required=True, help="Model name, e.g. gpt-5")
    parser.add_argument("--api_key", required=True, help="API key")
    parser.add_argument("--base_url", required=True, help="Model base URL")
    parser.add_argument("--max_workers", type=int, required=True)

    # Benchmark config
    parser.add_argument(
        "--max_tool_calls", type=int, required=True, help="Maximum tool calls allowed"
    )
    parser.add_argument(
        "--bench_data_path", required=True, help="Path to benchmark data JSON"
    )

    # Tools config
    parser.add_argument("--tool_information_seeking_path", required=True)

    parser.add_argument("--tool_personal_file_path", required=True)

    parser.add_argument("--tool_personal_chat_path", required=True)

    parser.add_argument(
        "--tool_config_path",
        default="benchmark-v1-mini/tool_config.json",
        help="工具配置文件路径（用于区分真实调用和模拟调用）",
    )

    args = parser.parse_args()
    config_dict = vars(args)
    print("=" * 20 + "CONFIG" + "=" * 20)
    for k, v in config_dict.items():
        print(f"{k}: {v}")
    print("=" * 40)

    main(config_dict)
