from typing import Dict, Callable
from openai import OpenAI
from logger_pool import LoggerPool
import sys
import asyncio
import json
import traceback
import os

sys.path.append(os.getcwd())

user_template = "The question is: {information}"

def check_tool_type(name: str):
    # todo optimize logic
    if "larm-mcp" in name:
        return "operate"
    if "xiaohongshu" in name:
        return "operate"
    else:
        return "search"


def forward(
    user_prompt: str,
    tools,
    tool_functions,
    item: Dict,
    logger_pool: LoggerPool,
    task_id: str,
    max_tool_calls: int = 20,
    model_name: str = None,
    system_prompt: str = None,
    config: Dict = None,
):
    """
    执行模型前向传播并处理工具调用。

    Args:
        user_prompt: 用户提示词
        tools: 可用工具列表
        tool_functions: 工具函数映射
        item: 任务数据项
        logger_pool: 日志池实例
        task_id: 任务ID
        max_tool_calls: 最大工具调用次数
        model_name: 模型名称
        system_prompt: 系统提示词

    Returns:
        包含响应结果的任务项
    """
    # 使用默认配置值

    result, num_tool_calls, messages, tool_calls = call_model(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        tools=tools,
        tool_functions=tool_functions,
        model_name=model_name,
        max_tool_calls=max_tool_calls,
        logger_pool=logger_pool,
        task_id=task_id,
        config=config,
    )

    item["response"] = result
    item["num_tool_calls"] = num_tool_calls
    item["messages"] = messages
    item["tool_calls"] = tool_calls
    return item


def call_model(
    system_prompt: str,
    user_prompt: str,
    tools: list = [],
    tool_functions: Dict[str, Callable] = {},
    model_name: str = "gpt-5",
    max_tool_calls: int = 20,
    logger_pool: LoggerPool = None,
    task_id: str = "unknown",
    config: Dict = None,
) -> str:
    """调用GPT模型并处理工具调用

    Args:
        system_prompt: 系统提示词
        user_prompt: 用户提示词
        tools: 可用的工具列表
        tool_functions: 工具名称到实现函数的映射
        model_name: 模型名称
        max_tool_calls: 最大工具调用次数
        logger_pool: 日志池实例
        task_id: 任务ID

    Returns:
        str: 模型的最终回答
    """
    api_key = config["api_key"]
    base_url = config["base_url"]
    client = OpenAI(api_key=api_key, base_url=base_url)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_template.format(information=user_prompt)},
    ]
    return_messages = messages.copy()
    tool_calls = []

    num_tool_calls = 0
    for _ in range(max_tool_calls):

        completion = client.chat.completions.create(
            model=model_name,
            messages=messages,
            # todo optimize the tool functions
            tools=tools[:128],
        )

        completion_dict = completion.model_dump()
        print(json.dumps(completion_dict, indent=2, ensure_ascii=False))

        print("--------------------------------")
        print(completion.choices[0].message.content)
        print(completion.choices[0].message.tool_calls)
        print("--------------------------------")

        messages.append(completion.choices[0].message)

        if completion.choices[0].finish_reason == "tool_calls":
            return_messages.append(
               { "role": "tool_calls", "tool_calls":str(completion.choices[0].message.tool_calls)}
            )
        else:
            return_messages.append(
                {"role": "assistant", "content": completion.choices[0].message.content}
            )


        if completion.choices[0].finish_reason == "stop":
            break

        tool_call_list = completion.choices[0].message.tool_calls

        for tool_call in tool_call_list:
            try:
                call_args = json.loads(tool_call.function.arguments)
                print(call_args)
                # getting the tool calls
                result = tool_functions[tool_call.function.name](**call_args)
                tool_type = check_tool_type(name=tool_call.function.name)

                # 记录工具调用日志
                if logger_pool:
                    logger_pool.write_tool_calls(
                        task_id=task_id,
                        tool_name=tool_call.function.name,
                        tool_type=tool_type,
                        input_data=call_args,
                        output_data=result,
                    )
                    tool_calls.append(
                        {
                            "tool_name": tool_call.function.name,
                            "tool_type": tool_type,
                            "input": call_args,
                            "output": result,
                        }
                    )

            except Exception as e:
                print(f"Error: {e}")

            print(f"result: {result}")
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": str(result)}
            )
            return_messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": str(result)}
            )

        num_tool_calls += 1

    return messages[-1].content.strip(), num_tool_calls, return_messages, tool_calls

