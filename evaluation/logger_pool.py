import os
import json
from typing import List, Dict, Optional


class LoggerPool:
    """
    管理实验日志的工具池，支持按实验和任务组织文件结构。

    每个实验(exp)创建一个文件夹，每个任务(task)在该文件夹下创建独立的JSONL文件记录工具调用。
    """

    def __init__(self, exp_name: str):
        """
        初始化日志池。

        Args:
            exp_name: 实验名称，用作文件夹标识
        """
        self.exp_name = exp_name
        self.base_dir = os.path.join(os.getcwd(), "logs")
        self.exp_dir = os.path.join(self.base_dir, self.exp_name)
        os.makedirs(self.base_dir, exist_ok=True)
        os.makedirs(self.exp_dir, exist_ok=True)

        # 全局计数器
        self.search_tool_calls_count = 0
        self.operate_tool_calls_count = 0

        # 任务级别的工具调用计数
        self.task_counters = {}

    def get_task_log_path(self, task_id: str) -> str:
        """
        获取指定任务的日志文件路径。

        Args:
            task_id: 任务ID

        Returns:
            任务日志文件的完整路径
        """
        return os.path.join(self.exp_dir, f"task_{task_id}.jsonl")

    def initialize_task_log(self, task_id: str) -> None:
        """
        为指定任务初始化日志文件。

        Args:
            task_id: 任务ID
        """
        log_path = self.get_task_log_path(task_id)
        if not os.path.exists(log_path):
            with open(log_path, "w", encoding="utf-8") as file:
                pass  # 创建空文件

        # 初始化任务计数器
        if task_id not in self.task_counters:
            self.task_counters[task_id] = {
                "search_tool_calls_count": 0,
                "operate_tool_calls_count": 0,
            }

    def write_tool_calls(
        self,
        task_id: str,
        tool_name: str,
        tool_type: str,
        input_data: Dict,
        output_data: Dict,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        记录工具调用到指定任务的日志文件中。

        Args:
            task_id: 任务ID
            tool_name: 工具名称
            tool_type: 工具类型 ("search" 或 "operate")
            input_data: 工具输入数据
            output_data: 工具输出数据
            metadata: 可选的元数据信息
        """
        if tool_type not in ("search", "operate"):
            return

        # 确保任务日志文件存在
        self.initialize_task_log(task_id)

        # 构建日志条目
        log_entry = {
            "tool_name": tool_name,
            "tool_type": tool_type,
            "input": input_data,
            "output": output_data,
            "timestamp": "auto",  # 可以后续扩展为实际时间戳
        }

        if metadata:
            log_entry["metadata"] = metadata

        # 写入到任务特定的日志文件
        log_path = self.get_task_log_path(task_id)
        with open(log_path, "a", encoding="utf-8") as file:
            file.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 更新全局计数器
        if tool_type == "search":
            self.search_tool_calls_count += 1
        elif tool_type == "operate":
            self.operate_tool_calls_count += 1

        # 更新任务级别计数器
        if task_id in self.task_counters:
            if tool_type == "search":
                self.task_counters[task_id]["search_tool_calls_count"] += 1
            elif tool_type == "operate":
                self.task_counters[task_id]["operate_tool_calls_count"] += 1

    def get_task_stats(self, task_id: str) -> Dict:
        """
        获取指定任务的统计信息。

        Args:
            task_id: 任务ID

        Returns:
            包含工具调用统计的字典
        """
        if task_id not in self.task_counters:
            return {"search_tool_calls_count": 0, "operate_tool_calls_count": 0}
        return self.task_counters[task_id].copy()

    def get_exp_stats(self) -> Dict:
        """
        获取整个实验的统计信息。

        Returns:
            包含实验级别统计的字典
        """
        return {
            "exp_name": self.exp_name,
            "total_search_tool_calls": self.search_tool_calls_count,
            "total_operate_tool_calls": self.operate_tool_calls_count,
            "total_tasks": len(self.task_counters),
            "task_stats": self.task_counters.copy(),
        }

    def list_task_files(self) -> List[str]:
        """
        列出实验中所有任务日志文件。

        Returns:
            任务日志文件路径列表
        """
        if not os.path.exists(self.exp_dir):
            return []

        return [
            f
            for f in os.listdir(self.exp_dir)
            if f.startswith("task_") and f.endswith(".jsonl")
        ]

    def get_experiment_summary(self) -> Dict:
        """
        生成实验摘要信息。

        Returns:
            包含实验详细摘要的字典
        """
        task_files = self.list_task_files()
        task_ids = [f.replace("task_", "").replace(".jsonl", "") for f in task_files]

        return {
            "experiment_name": self.exp_name,
            "experiment_dir": self.exp_dir,
            "total_tasks_processed": len(task_ids),
            "task_ids": task_ids,
            "global_stats": {
                "search_tool_calls": self.search_tool_calls_count,
                "operate_tool_calls": self.operate_tool_calls_count,
            },
            "per_task_stats": {
                task_id: self.get_task_stats(task_id) for task_id in task_ids
            },
        }
