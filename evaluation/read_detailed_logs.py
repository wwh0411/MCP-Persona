#!/usr/bin/env python3
"""
读取和分析详细评估日志的示例脚本

这个脚本展示如何读取和处理新的详细评估日志文件，
包括 LLM-as-a-judge 的中间过程和结果。
"""

import json
import argparse
from typing import Dict, List, Any
from pathlib import Path


def load_detailed_log(log_path: str) -> List[Dict[str, Any]]:
    """
    加载详细的评估日志文件

    Args:
        log_path: 日志文件路径

    Returns:
        日志条目的列表
    """
    log_entries = []

    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if line.strip():
                    try:
                        entry = json.loads(line.strip())
                        log_entries.append(entry)
                    except json.JSONDecodeError as e:
                        print(f"警告: 第 {line_num} 行 JSON 解析错误: {e}")
                        continue

    except FileNotFoundError:
        print(f"错误: 文件 {log_path} 不存在")
        return []
    except Exception as e:
        print(f"错误: 读取文件时发生异常: {e}")
        return []

    return log_entries


def analyze_judge_results(log_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    分析 LLM-as-a-judge 的结果

    Args:
        log_entries: 日志条目列表

    Returns:
        分析结果统计
    """
    analysis = {
        "total_tasks": len(log_entries),
        "search_evaluations": [],
        "operation_evaluations": [],
        "judge_usage_stats": {
            "total_prompt_tokens": 0,
            "total_completion_tokens": 0,
            "total_tokens": 0,
            "api_calls": 0
        },
        "success_rate": 0,
        "average_scores": {}
    }

    valid_tasks = 0
    search_scores = []
    operation_scores = []

    for entry in log_entries:
        result = entry.get("result", {})
        detailed_log = result.get("detailed_log", {})

        # 分析搜索评估
        search_eval = detailed_log.get("search_evaluation")
        if search_eval:
            analysis["search_evaluations"].append(search_eval)
            if search_eval.get("success"):
                valid_tasks += 1
                if "usage" in search_eval:
                    usage = search_eval["usage"]
                    analysis["judge_usage_stats"]["total_prompt_tokens"] += usage.get("prompt_tokens", 0) or 0
                    analysis["judge_usage_stats"]["total_completion_tokens"] += usage.get("completion_tokens", 0) or 0
                    analysis["judge_usage_stats"]["total_tokens"] += usage.get("total_tokens", 0) or 0
                    analysis["judge_usage_stats"]["api_calls"] += 1

                score = search_eval.get("score")
                if score is not None:
                    search_scores.append(int(score))

        # 分析操作评估
        operation_eval = detailed_log.get("operation_evaluation")
        if operation_eval:
            analysis["operation_evaluations"].append(operation_eval)

            # 统计工具效果总结的token使用
            effects_process = operation_eval.get("tool_effects_process")
            if effects_process and effects_process.get("success") and "usage" in effects_process:
                usage = effects_process["usage"]
                analysis["judge_usage_stats"]["total_prompt_tokens"] += usage.get("prompt_tokens", 0) or 0
                analysis["judge_usage_stats"]["total_completion_tokens"] += usage.get("completion_tokens", 0) or 0
                analysis["judge_usage_stats"]["total_tokens"] += usage.get("total_tokens", 0) or 0
                analysis["judge_usage_stats"]["api_calls"] += 1

            # 统计操作匹配评判的token使用
            operation_judge = operation_eval.get("operation_judge")
            if operation_judge and operation_judge.get("success") and "usage" in operation_judge:
                usage = operation_judge["usage"]
                analysis["judge_usage_stats"]["total_prompt_tokens"] += usage.get("prompt_tokens", 0) or 0
                analysis["judge_usage_stats"]["total_completion_tokens"] += usage.get("completion_tokens", 0) or 0
                analysis["judge_usage_stats"]["total_tokens"] += usage.get("total_tokens", 0) or 0
                analysis["judge_usage_stats"]["api_calls"] += 1

            score = operation_eval.get("final_score")
            if score is not None:
                operation_scores.append(int(score))

    # 计算成功率
    analysis["success_rate"] = (valid_tasks / len(log_entries) * 100) if log_entries else 0

    # 计算平均分数
    if search_scores:
        analysis["average_scores"]["search"] = sum(search_scores) / len(search_scores)

    if operation_scores:
        analysis["average_scores"]["operation"] = sum(operation_scores) / len(operation_scores)

    return analysis


def print_detailed_task_summary(log_entries: List[Dict[str, Any]], task_ids: List[int] = None):
    """
    打印指定任务的详细摘要

    Args:
        log_entries: 日志条目列表
        task_ids: 要打印的任务ID列表，如果为None则打印所有任务
    """
    for entry in log_entries:
        task_id = entry.get("task_id")
        if task_ids is not None and task_id not in task_ids:
            continue

        result = entry.get("result", {})
        detailed_log = result.get("detailed_log", {})

        print(f"\n{'='*80}")
        print(f"📋 任务 {task_id} 详细摘要")
        print(f"{'='*80}")

        # 基本信息
        print(f"🏷️  任务类型: {result.get('task_types', [])}")
        print(f"🔧 工具调用次数: {result.get('tool_calling_records_count', 0)}")
        print(f"🎯 最终分数: {result.get('final_score', 0):.3f}")

        # 搜索评估详情
        search_eval = detailed_log.get("search_evaluation")
        if search_eval:
            print(f"\n🔍 搜索评估详情:")
            print(f"   • 成功: {search_eval.get('success', False)}")
            print(f"   • 分数: {search_eval.get('score', 'N/A')}")
            print(f"   • 模型响应: {search_eval.get('raw_response', 'N/A')}")
            if search_eval.get("usage"):
                usage = search_eval["usage"]
                print(f"   • Token使用: {usage.get('total_tokens', 0)} (prompt: {usage.get('prompt_tokens', 0)}, completion: {usage.get('completion_tokens', 0)})")

        # 操作评估详情
        operation_eval = detailed_log.get("operation_evaluation")
        if operation_eval:
            print(f"\n⚙️  操作评估详情:")
            print(f"   • 工具调用总数: {operation_eval.get('tool_calls_count', 0)}")
            print(f"   • 成功工具调用: {operation_eval.get('successful_calls_count', 0)}")
            print(f"   • 最终分数: {operation_eval.get('final_score', 0)}")

            # 工具效果总结
            effects_summary = operation_eval.get("tool_effects_summary")
            if effects_summary:
                print(f"   • 工具效果总结: {effects_summary}")

            # 操作匹配评判
            operation_judge = operation_eval.get("operation_judge")
            if operation_judge:
                print(f"   • 操作匹配分数: {operation_judge.get('score', 'N/A')}")
                print(f"   • 操作匹配响应: {operation_judge.get('raw_response', 'N/A')}")

        print(f"\n🕐 时间戳: {entry.get('timestamp', 'N/A')}")


def main():
    parser = argparse.ArgumentParser(description="分析详细评估日志")
    parser.add_argument("--log_path", required=True, help="详细日志文件路径")
    parser.add_argument("--task_ids", nargs="+", type=int, help="要分析的任务ID列表 (可选)")
    parser.add_argument("--analysis", action="store_true", help="显示整体分析结果")

    args = parser.parse_args()

    # 加载日志
    print(f"📁 加载日志文件: {args.log_path}")
    log_entries = load_detailed_log(args.log_path)

    if not log_entries:
        print("❌ 没有找到有效的日志条目")
        return

    print(f"✅ 成功加载 {len(log_entries)} 条日志条目")

    # 显示整体分析
    if args.analysis:
        print(f"\n📊 整体分析结果")
        print(f"{'='*60}")
        analysis = analyze_judge_results(log_entries)

        print(f"📋 任务统计:")
        print(f"   • 总任务数: {analysis['total_tasks']}")
        print(f"   • 成功评估数: {len([e for e in log_entries if e.get('result', {}).get('detailed_log', {}).get('search_evaluation', {}).get('success') or e.get('result', {}).get('detailed_log', {}).get('operation_evaluation', {}).get('tool_effects_process', {}).get('success')])}")
        print(f"   • 成功率: {analysis['success_rate']:.1f}%")

        print(f"\n🔍 Token使用统计:")
        usage = analysis['judge_usage_stats']
        print(f"   • 总API调用次数: {usage['api_calls']}")
        print(f"   • 总Token使用: {usage['total_tokens']}")
        print(f"   • 平均每次调用Token: {usage['total_tokens'] / usage['api_calls']:.1f}" if usage['api_calls'] > 0 else "   • 平均每次调用Token: N/A")

        print(f"\n📈 平均分数:")
        for task_type, avg_score in analysis['average_scores'].items():
            print(f"   • {task_type}: {avg_score:.2f}")

    # 显示任务详情
    print(f"\n📝 任务详情摘要")
    print_detailed_task_summary(log_entries, args.task_ids)


if __name__ == "__main__":
    main()