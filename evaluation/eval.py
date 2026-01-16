import json
import os
import argparse
from typing import Dict, List
from datetime import datetime
import re
from openai import OpenAI


def parse_answer(text):
    """
    Parses the last integer from the text.
    """
    # Look for the last number in the string
    numbers = re.findall(r"-?\d+", text)
    if not numbers:
        return 0
    return numbers[-1]


# def latest_modified_dir(path="."):
#     dirs = [d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
#     if not dirs:
#         return None

#     latest = max(dirs, key=lambda d: os.path.getmtime(os.path.join(path, d)))
#     print(f"Getting Latest timestep: {latest}")
#     return latest


# def latest_modified_dir(path="."):
#     dirs = [
#         d for d in os.listdir(path)
#         if os.path.isdir(os.path.join(path, d))
#     ]
#     if not dirs:
#         return None

#     def parse_ts(dirname):
#         # 目录格式：YYYYMMDD-HHMMSS
#         return datetime.strptime(dirname, "%Y%m%d-%H%M%S")

#     latest = max(dirs, key=parse_ts)

#     return parse_ts(latest)


def latest_modified_dir(path="."):
    # 获取指定路径下的所有条目，并拼接完整路径
    entries = [os.path.join(path, d) for d in os.listdir(path)]
    # 筛选出目录，且目录名符合YYYYMMDD-HHMMSS格式
    valid_dirs = []
    for entry in entries:
        if os.path.isdir(entry):
            dirname = os.path.basename(entry)
            try:
                # 尝试解析目录名为时间对象，验证格式是否正确
                ts = datetime.strptime(dirname, "%Y%m%d-%H%M%S")
                valid_dirs.append((ts, dirname))  # 保存时间对象和目录名
            except ValueError:
                # 跳过格式不符合的目录
                continue
    
    if not valid_dirs:
        # 没有符合格式的目录时返回None
        return None
    
    # 按时间对象排序，取最大（最新）的那个
    latest_ts, latest_dir = max(valid_dirs, key=lambda x: x[0])
    
    # 如果你想返回时间对象，用这行
    return latest_dir


def llm_judge_response(
    gt_answer: str, model_response: str, client: OpenAI, judge_model: str = "gpt-4"
) -> tuple[int, dict]:
    """
    Use LLM as a judge to compare model response with ground truth.

    Args:
        gt_answer: Ground truth answer
        model_response: Model's response to evaluate
        client: OpenAI client instance
        judge_model: Model to use for judging (default: gpt-4)

    Returns:
        tuple[int, dict]: Score (0, 1, or 2) and detailed judge information
    """

    prompt = f"""You are an expert judge evaluating model responses. Please compare the model's response with the ground truth answer and provide a score.

Ground Truth Answer:
{gt_answer}

Model Response:
{model_response}

Scoring Criteria:
- 0: Completely incorrect or unrelated response
- 1: Partially correct or contains some relevant information but missing key details
- 2: Fully correct and comprehensive response that matches the ground truth

Please analyze the content and provide only a single number (0, 1, or 2) as your score.

Score:"""

    judge_info = {
        "ground_truth": gt_answer,
        "model_response": model_response,
        "prompt": prompt,
        "judge_model": judge_model,
        "success": False,
        "error": None,
        "raw_response": None,
        "score": None
    }

    try:
        response = client.chat.completions.create(
            model=judge_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise and fair judge evaluating AI responses.",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=10,
            temperature=0.1,
        )

        score_text = response.choices[0].message.content.strip()
        score = parse_answer(score_text)

        # 记录详细信息
        judge_info.update({
            "success": True,
            "raw_response": score_text,
            "score": score,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
                "completion_tokens": response.usage.completion_tokens if response.usage else None,
                "total_tokens": response.usage.total_tokens if response.usage else None
            }
        })

        return score, judge_info

    except Exception as e:
        error_msg = f"Error in LLM judging: {e}"
        print(error_msg)
        judge_info["error"] = error_msg
        return 0, judge_info


def get_gt_judge_score(
    task_data: Dict, judge_model: str = "gpt-4", config: Dict = None
) -> tuple[int, dict]:
    """
    Evaluate search-type tasks using LLM as a judge.

    Args:
        task_data: Dictionary containing gt (ground truth) and response
        judge_model: Model to use for judging (default: gpt-4)
        config: Configuration dictionary

    Returns:
        tuple[int, dict]: Score (0, 1, or 2) and detailed judge information
    """
    gt_answer = task_data["gt"]
    response = task_data["response"]

    # Initialize OpenAI client with API key from environment
    api_key = config["api_key"]
    base_url = config["base_url"]

    client = OpenAI(api_key=api_key, base_url=base_url)

    # Use LLM judge
    print(f"Using LLM judge ({judge_model}) to evaluate response...")
    score, judge_info = llm_judge_response(gt_answer, response, client, judge_model)
    print(f"LLM judge score: {score}")

    try:
        score = int(score)
    except Exception as e:
        score = 0

    return score, judge_info


def extract_successful_tool_calls(tool_calls: List[Dict]) -> List[Dict]:
    """
    Extract successful tool calls by filtering out calls with errors.

    Args:
        tool_calls: List of tool call dictionaries

    Returns:
        List of successful tool calls
    """
    successful_calls = []

    for call in tool_calls:
        output = call.get("output", "")
        if output:
            if "success" in output and output["success"] is True:
                successful_calls.append(call)

    return successful_calls


def summarize_tool_effects(tool_calls: List[Dict], client: OpenAI, model: str) -> tuple[str, dict]:
    """
    Use LLM to summarize the actual effects of successful tool calls.

    Args:
        tool_calls: List of successful tool calls
        client: OpenAI client
        model: Model name for summarization

    Returns:
        tuple[str, dict]: String summary of tool effects and detailed process information
    """
    process_info = {
        "tool_calls_count": len(tool_calls),
        "successful_calls": [],
        "model": model,
        "success": False,
        "error": None,
        "prompt": None,
        "raw_response": None,
        "summary": None,
        "usage": None
    }

    if not tool_calls:
        process_info["summary"] = "No successful tool calls were made."
        return process_info["summary"], process_info

    # Format tool calls for LLM analysis
    tool_descriptions = []
    for i, call in enumerate(tool_calls, 1):
        tool_name = call.get("tool_name", "unknown")
        tool_input = call.get("input", {})
        tool_output = call.get("output", "")

        description = f"Tool Call {i}: {tool_name}\n"
        description += f"Input: {json.dumps(tool_input, ensure_ascii=False)}\n"
        description += f"Output: {tool_output}\n"
        tool_descriptions.append(description)

        # 记录成功的工具调用详情
        process_info["successful_calls"].append({
            "index": i,
            "tool_name": tool_name,
            "input": tool_input,
            "output": tool_output
        })

    prompt = f"""Please summarize the actual effects of these successful tool calls in one sentence.
The summary should follow the format: "The user [action] [details]".

Tool calls:
{chr(10).join(tool_descriptions)}

Example format: "The user sent an email to john@example.com with the subject 'Meeting Update'"
Provide only the summary sentence:"""

    process_info["prompt"] = prompt

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a precise assistant that summarizes tool call effects."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.1
        )

        summary = response.choices[0].message.content.strip()

        process_info.update({
            "success": True,
            "summary": summary,
            "raw_response": summary,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
                "completion_tokens": response.usage.completion_tokens if response.usage else None,
                "total_tokens": response.usage.total_tokens if response.usage else None
            }
        })

        return summary, process_info

    except Exception as e:
        error_msg = f"Error summarizing tool effects: {e}"
        print(error_msg)
        process_info["error"] = error_msg
        process_info["summary"] = "Failed to summarize tool effects."
        return process_info["summary"], process_info


def judge_operation_match(target_operation: str, actual_effects: str, client: OpenAI, model: str) -> tuple[int, dict]:
    """
    Use LLM as a judge to compare target operation with actual effects.

    Args:
        target_operation: The intended operation description
        actual_effects: Summary of actual tool call effects
        client: OpenAI client
        model: Model name for judging

    Returns:
        tuple[int, dict]: Score (0, 1, or 2) and detailed judge information
    """
    prompt = f"""You are evaluating whether the actual effects of tool calls match the target operation.

Target Operation (what should have happened):
{target_operation}

Actual Effects (what actually happened):
{actual_effects}

Scoring Criteria:
- 0: Complete mismatch - the actual effects don't match the target operation at all
- 1: Partial match - some aspects are correct but missing important details or have deviations
- 2: Perfect match - the actual effects correctly accomplish the target operation

Please analyze and provide only a single number (0, 1, or 2) as your score.

Score:"""

    judge_info = {
        "target_operation": target_operation,
        "actual_effects": actual_effects,
        "prompt": prompt,
        "judge_model": model,
        "success": False,
        "error": None,
        "raw_response": None,
        "score": None,
        "usage": None
    }

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a fair and precise judge evaluating operation completion."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=10,
            temperature=0.1
        )

        score_text = response.choices[0].message.content.strip()
        score = parse_answer(score_text)

        judge_info.update({
            "success": True,
            "raw_response": score_text,
            "score": score,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
                "completion_tokens": response.usage.completion_tokens if response.usage else None,
                "total_tokens": response.usage.total_tokens if response.usage else None
            }
        })

        return score, judge_info

    except Exception as e:
        error_msg = f"Error in operation judging: {e}"
        print(error_msg)
        judge_info["error"] = error_msg
        return 0, judge_info


def get_operate_score(task_data: Dict, config: Dict = None) -> tuple[int, dict]:
    """
    Evaluate operation-type tasks by analyzing tool call success and effectiveness.

    Args:
        task_data: Dictionary containing tool calls, model response, and instructions
        config: Configuration dictionary containing API settings

    Returns:
        tuple[int, dict]: Score (0, 1, or 2) and detailed operation evaluation information
    """
    tool_calls = task_data.get("tool_calls", [])
    model_response = task_data.get("model_response", "")
    instructions = task_data.get("final_instructions", "")

    process_info = {
        "tool_calls_count": len(tool_calls),
        "instructions": instructions,
        "model_response": model_response,
        "successful_calls_count": 0,
        "successful_calls": [],
        "tool_effects_summary": None,
        "tool_effects_process": None,
        "operation_judge": None,
        "final_score": 0,
        "error": None
    }

    print(f"Evaluating {len(tool_calls)} tool calls for operation score...")

    # Initialize OpenAI client
    api_key = config["api_key"]
    base_url = config["base_url"]
    client = OpenAI(api_key=api_key, base_url=base_url)
    judge_model = config.get("judge_model", "gpt-4")

    # Step 1: Extract successful tool calls
    successful_calls = extract_successful_tool_calls(tool_calls)
    process_info["successful_calls_count"] = len(successful_calls)
    process_info["successful_calls"] = successful_calls

    print(f"Found {len(successful_calls)} successful tool calls out of {len(tool_calls)}")

    if not successful_calls:
        print("No successful tool calls found, returning score 0")
        process_info["error"] = "No successful tool calls found"
        return 0, process_info

    # Step 2: Summarize actual effects
    print("Summarizing actual tool effects...")
    actual_effects, effects_process = summarize_tool_effects(successful_calls, client, judge_model)
    process_info["tool_effects_summary"] = actual_effects
    process_info["tool_effects_process"] = effects_process

    print(f"Actual effects summary: {actual_effects}")

    # Step 3: Compare with target operation using LLM judge
    print("Comparing with target operation...")
    score, operation_judge_info = judge_operation_match(instructions, actual_effects, client, judge_model)
    process_info["operation_judge"] = operation_judge_info

    print(f"Operation score: {score}")

    try:
        score = int(score)
    except Exception as e:
        score = 0
        process_info["error"] = f"Failed to convert score to int: {e}"

    process_info["final_score"] = score
    return score, process_info


def check_single(
    task_data: Dict,
    tool_calling_records: List[Dict],
    judge_model: str = "gpt-4",
    config: Dict = None,
    task_id: int = None,
) -> Dict:
    """
    Evaluate single task by combining search and operation scores.

    Args:
        task_data: Task data containing query and results
        tool_calling_records: Records of tool calls made during task execution
        judge_model: Model to use for LLM judging
        config: Configuration dictionary
        task_id: Task identifier for logging

    Returns:
        Dict: Detailed evaluation results including scores and metadata
    """
    # getting data types
    query_types = task_data["query"]["type"]
    gt_judge_score = -1
    operate_judge_score = -1
    gt_judge_normalized = -1
    operate_judge_normalized = -1

    # 详细的日志信息
    detailed_log = {
        "task_id": task_id,
        "query": task_data.get("query", {}),
        "tool_calling_records": tool_calling_records,
        "task_types": query_types,
        "evaluation_start_time": datetime.now().isoformat(),
        "search_evaluation": None,
        "operation_evaluation": None,
        "final_scores": {}
    }

    print(f"\n{'='*60}")
    print(f"📋 Evaluating Task {task_id if task_id is not None else 'Unknown'}")
    print(f"🏷️  Task Types: {query_types}")
    print(f"🔧 Tool Calls: {len(tool_calling_records)} attempts")
    print(f"{'='*60}")

    # Evaluate search component
    if "search" in query_types:
        print(f"\n🔍 Evaluating SEARCH component...")
        gt_judge_score, search_judge_info = get_gt_judge_score(
            task_data=task_data["query"], judge_model=judge_model, config=config
        )
        gt_judge_normalized = gt_judge_score / 2.0

        detailed_log["search_evaluation"] = search_judge_info
        detailed_log["final_scores"]["search"] = {
            "raw_score": gt_judge_score,
            "normalized_score": gt_judge_normalized
        }

        print(f"✅ SEARCH Score: {gt_judge_score}/2 (normalized: {gt_judge_normalized:.2f})")
    else:
        print(f"\n⏭️  No SEARCH component in this task")

    # Evaluate operation component
    if "operate" in query_types:
        print(f"\n⚙️  Evaluating OPERATION component...")
        # 需要为 operation 添加 tool_calls 信息
        task_data_query = task_data["query"]
        task_data_query["tool_calls"] = tool_calling_records

        operate_judge_score, operation_info = get_operate_score(task_data=task_data_query, config=config)
        operate_judge_normalized = operate_judge_score / 2.0

        detailed_log["operation_evaluation"] = operation_info
        detailed_log["final_scores"]["operation"] = {
            "raw_score": operate_judge_score,
            "normalized_score": operate_judge_normalized
        }

        print(f"✅ OPERATION Score: {operate_judge_score}/2 (normalized: {operate_judge_normalized:.2f})")
    else:
        print(f"\n⏭️  No OPERATION component in this task")

    # Calculate final score
    if gt_judge_score == -1:
        final_score = operate_judge_normalized
        score_breakdown = f"OPERATION only: {final_score:.2f}"
    elif operate_judge_score == -1:
        final_score = gt_judge_normalized
        score_breakdown = f"SEARCH only: {final_score:.2f}"
    else:
        final_score = 0.5 * operate_judge_normalized + 0.5 * gt_judge_normalized
        score_breakdown = f"Combined: SEARCH({gt_judge_normalized:.2f}) + OPERATION({operate_judge_normalized:.2f}) = {final_score:.2f}"

    detailed_log["final_scores"]["overall"] = {
        "final_score": final_score,
        "score_breakdown": score_breakdown
    }
    detailed_log["evaluation_end_time"] = datetime.now().isoformat()

    print(f"\n🎯 Final Score: {final_score:.2f}")
    print(f"📊 Breakdown: {score_breakdown}")
    print(f"{'='*60}")

    # Return detailed results
    result = {
        "task_id": task_id,
        "task_types": query_types,
        "search_raw_score": gt_judge_score,
        "search_normalized_score": gt_judge_normalized,
        "operate_raw_score": operate_judge_score,
        "operate_normalized_score": operate_judge_normalized,
        "final_score": final_score,
        "tool_calling_records_count": len(tool_calling_records),
        "detailed_log": detailed_log
    }

    return result


def generate_evaluation_report(results: List[Dict]) -> Dict:
    """
    Generate comprehensive evaluation statistics from results.

    Args:
        results: List of evaluation result dictionaries

    Returns:
        Dict: Comprehensive statistics report
    """
    if not results:
        return {"error": "No results to analyze"}

    # Extract final scores
    final_scores = [r["final_score"] for r in results if r.get("final_score", -1) != -1]

    # Task type analysis
    search_tasks = [r for r in results if r.get("search_raw_score", -1) != -1]
    operate_tasks = [r for r in results if r.get("operate_raw_score", -1) != -1]
    mixed_tasks = [r for r in results if r.get("search_raw_score", -1) != -1 and r.get("operate_raw_score", -1) != -1]

    # Component statistics
    search_scores = [r["search_normalized_score"] for r in search_tasks if r.get("search_normalized_score", -1) != -1]
    operate_scores = [r["operate_normalized_score"] for r in operate_tasks if r.get("operate_normalized_score", -1) != -1]

    # Score distribution
    score_ranges = {
        "Excellent (0.8-1.0]": len([s for s in final_scores if 0.8 < s <= 1.0]),
        "Good (0.6-0.8]": len([s for s in final_scores if 0.6 < s <= 0.8]),
        "Fair (0.4-0.6]": len([s for s in final_scores if 0.4 < s <= 0.6]),
        "Poor (0.2-0.4]": len([s for s in final_scores if 0.2 < s <= 0.4]),
        "Very Poor [0.0-0.2]": len([s for s in final_scores if 0.0 <= s <= 0.2])
    }

    report = {
        "total_tasks": len(results),
        "average_final_score": sum(final_scores) / len(final_scores) if final_scores else 0,
        "task_type_breakdown": {
            "search_only": len(search_tasks) - len(mixed_tasks),
            "operate_only": len(operate_tasks) - len(mixed_tasks),
            "mixed": len(mixed_tasks),
            "search_total": len(search_tasks),
            "operate_total": len(operate_tasks)
        },
        "component_averages": {
            "search": sum(search_scores) / len(search_scores) if search_scores else 0,
            "operate": sum(operate_scores) / len(operate_scores) if operate_scores else 0
        },
        "score_distribution": score_ranges
    }

    return report


def print_evaluation_report(report: Dict):
    """
    Print formatted evaluation report.

    Args:
        report: Statistics report dictionary
    """
    print(f"\n{'='*80}")
    print(f" COMPREHENSIVE EVALUATION REPORT")
    print(f"{'='*80}")

    if "error" in report:
        print(f"❌ {report['error']}")
        return

    # Overall Statistics
    print(f"\n🎯 OVERALL STATISTICS")
    print(f"├─ Total Tasks Evaluated: {report['total_tasks']}")
    print(f"└─ Average Final Score: {report['average_final_score']:.3f}")

    # Task Type Breakdown
    types = report["task_type_breakdown"]
    print(f"\n TASK TYPE BREAKDOWN")
    print(f"├─ Search Only: {types['search_only']} tasks")
    print(f"├─ Operation Only: {types['operate_only']} tasks")
    print(f"├─ Mixed (Search + Operation): {types['mixed']} tasks")
    print(f"└─ Total: {types['search_total']} search, {types['operate_total']} operation")

    # Component Performance
    comp = report["component_averages"]
    print(f"\n COMPONENT PERFORMANCE")
    print(f"├─ Search Component Average: {comp['search']:.3f}")
    print(f"└─ Operation Component Average: {comp['operate']:.3f}")

    # Score Distribution
    dist = report["score_distribution"]
    print(f"\n SCORE DISTRIBUTION")
    for range_name, count in dist.items():
        percentage = (count / report['total_tasks']) * 100 if report['total_tasks'] > 0 else 0
        print(f"├─ {range_name}: {count} tasks ({percentage:.1f}%)")

    print(f"\n{'='*80}")


def main(config: Dict):
    time_stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    print("=" * 20 + "CONFIG" + "=" * 20)
    for k, v in config.items():
        print(f"{k}: {v}")
    print("=" * 40)

    base_dir = "logs"
    model_name = config["model_name"]
    base_path = os.path.join(
        os.path.join(base_dir, model_name),
        latest_modified_dir(path=os.path.join(base_dir, model_name)),
    )
    result_path = os.path.join(base_path, "results.jsonl")

    # 创建详细的日志文件路径
    detailed_log_path = os.path.join(base_path, f"detailed_evaluation_log_{time_stamp}.jsonl")

    # Store detailed results for statistics
    detailed_results = []

    print(f"\n📁 Reading results from: {result_path}")
    print(f"📝 Detailed log will be saved to: {detailed_log_path}")

    with open(result_path, "r", encoding="utf-8") as file:
        for line in file:
            task_data = json.loads(line)
            task_id = task_data.get("id", None)
            if task_id is None:
                print("Error! task id is not found!")
                continue
            task_tool_calling_path = os.path.join(base_path, f"task_{task_id}.jsonl")
            tool_calling_records = []
            if os.path.exists(task_tool_calling_path):
                with open(task_tool_calling_path, "r", encoding="utf-8") as tool_file:
                    for line in tool_file:
                        tool_calling_records.append(json.loads(line))
            print(
                f"Found {len(tool_calling_records)} tool calling tries for task id {task_id}"
            )

            # getting the detailed score result
            result = check_single(
                task_data=task_data,
                tool_calling_records=tool_calling_records,
                judge_model=config.get("judge_model", "gpt-4"),
                config=config,
                task_id=task_id
            )
            detailed_results.append(result)

            # 实时写入详细日志到文件
            with open(detailed_log_path, "a", encoding="utf-8") as log_file:
                log_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "config": config,
                    "task_id": task_id,
                    "result": result,
                    "original_task_data": task_data
                }
                log_file.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
                log_file.flush()  # 确保实时写入

    # 生成最终的汇总报告
    if detailed_results:
        # 生成详细的最终报告
        final_report = {
            "timestamp": datetime.now().isoformat(),
            "config": config,
            "evaluation_summary": {
                "total_tasks": len(detailed_results),
                "evaluated_tasks": len([r for r in detailed_results if r.get("final_score", -1) != -1])
            },
            "detailed_results": detailed_results
        }

        # 保存最终汇总报告
        final_report_path = os.path.join(base_path, f"final_evaluation_report_{time_stamp}.json")
        with open(final_report_path, "w", encoding="utf-8") as report_file:
            json.dump(final_report, report_file, ensure_ascii=False, indent=2)

        print(f"\n📊 Final report saved to: {final_report_path}")

        # Generate and print comprehensive report
        report = generate_evaluation_report(detailed_results)
        print_evaluation_report(report)

        # Also keep the original simple statistics
        final_scores = [r["final_score"] for r in detailed_results if r["final_score"] != -1]
        print(f"\n📝 SUMMARY")
        print(f"Total tasks: {len(final_scores)}")
        print(f"Average Score: {sum(final_scores) / len(final_scores):.3f}")

        # 添加日志文件位置信息
        print(f"\n📁 Files Generated:")
        print(f"  • Detailed log: {detailed_log_path}")
        print(f"  • Final report: {final_report_path}")
    else:
        print("No valid results found for evaluation.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    # API config
    parser.add_argument("--model_name", required=True, help="Model name, e.g. gpt-5")
    parser.add_argument(
        "--bench_data_path", required=True, help="Path to benchmark data JSON"
    )
    parser.add_argument(
        "--bench_tools_config_path", required=True, help="Path to tools config JSON"
    )
    parser.add_argument("--max_workers", type=int, required=True)
    parser.add_argument(
        "--judge_model",
        default="gpt-4o",
        help="Model to use for LLM judging (default: gpt-4)",
    )
    parser.add_argument("--api_key", required=True, help="API key")
    parser.add_argument("--base_url", required=True, help="Model base URL")

    args = parser.parse_args()
    config_dict = vars(args)
    main(config_dict)
