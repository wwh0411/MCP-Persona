"""
Real Tool Caller - 真实 MCP 工具调用接口

提供与 fake_tool_caller 类似的接口，但调用真实的 MCP 工具而不是模拟工具。
支持根据配置决定是否使用真实调用。

Author: Claude Code
"""

import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import sys

# Add to path for imports
# sys.path.append("/data/xiyuanyang/MCP-Persona")
# sys.path.append("/data/xiyuanyang/MCP-Persona/tool_calling")
sys.path.append(os.getcwd())

# MCP modules
from mcp_modules.server_manager import MultiServerManager
from mcp_simulate.fake_tool_caller import call_fake_tool



def load_server_configs(config_path: Path):
    """从 MCP config 文件加载并转换 server 配置"""
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    servers = []

    for name, conf in cfg.get("mcpServers", {}).items():
        if conf.get("transport") == "sse":
            servers.append(
                {
                    "name": name,
                    "url": conf.get("url"),
                    "transport": conf.get("transport", "sse"),
                }
            )
        else:
            # 安全地获取 command
            command = conf.get("command")
            args = conf.get("args", [";"])

            # 只有当 command 不为 None 时才添加服务器配置
            if command:
                if isinstance(command, list):
                    full_command = command + args
                else:
                    full_command = [command] + args

                servers.append(
                    {
                        "name": name,
                        "command": full_command,
                        "env": conf.get("env"),
                        "cwd": conf.get("cwd"),
                        "transport": conf.get("transport", "stdio"),
                        "port": conf.get("port", None),
                        "endpoint": conf.get("endpoint", "/mcp"),
                    }
                )
            else:
                logging.warning(f"Skipping server {name}: command is None")

    return servers


class RealToolError(Exception):
    """Real tool 相关错误的基类"""

    pass


class ToolNotFoundError(RealToolError):
    """找不到指定的工具"""

    pass


class ToolCaller:
    """真实工具调用器

    支持根据配置决定使用真实 MCP 工具调用还是 fake tool 模拟调用。
    information-seeking 类型的工具使用真实调用，其他类型使用模拟调用。
    """

    def __init__(self, tool_config_path: str = "benchmark-v1-mini/tool_config.json"):
        """初始化真实工具调用器

        Args:
            tool_config_path: 工具配置文件路径
        """
        self.tool_config_path = tool_config_path
        self.tool_configs = self._load_tool_configs()
        self.real_server_manager = None
        self._real_tools_loaded = False

    def _load_tool_configs(self) -> List[Dict[str, Any]]:
        """加载工具配置"""
        try:
            with open(self.tool_config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning(f"Tool config file not found: {self.tool_config_path}")
            return []
        except json.JSONDecodeError as e:
            logging.error(f"Invalid JSON in tool config file: {e}")
            return []

    def _get_tool_type(self, tool_key: str) -> str:
        """根据工具键获取工具类型

        Args:
            tool_key: 工具键，格式如 "medical-mcp:search-drugs" 或 "xiaohongshu:check_login_status"

        Returns:
            工具类型：information-seeking, personal-chat, personal-file 等
        """
        server_name = tool_key.split(":")[0] if ":" in tool_key else tool_key

        for config in self.tool_configs:
            if config.get("server_name") == server_name:
                return config.get("mcp_type", "unknown")

        return "unknown"

    def _should_use_real_call(self, tool_key: str) -> bool:
        """判断是否应该使用真实调用

        Args:
            tool_key: 工具键

        Returns:
            是否使用真实调用
        """
        tool_type = self._get_tool_type(tool_key)
        print(f"Tool Type: {tool_type}")

        # information-seeking 类型使用真实调用
        if tool_type == "information-seeking":
            return True

        # 检查配置文件中的 simulation 设置
        server_name = tool_key.split(":")[0] if ":" in tool_key else tool_key
        for config in self.tool_configs:
            if config.get("server_name") == server_name:
                # simulation=false 表示使用真实调用
                return not config.get("simulation", True)

        # 默认使用模拟调用
        return False

    async def _ensure_real_tools_loaded(self):
        """确保真实工具已加载"""
        if self._real_tools_loaded:
            return

        # 获取需要真实调用的工具配置
        real_tool_configs = []
        real_tool_config_paths = []

        for config in self.tool_configs:
            if not config.get("simulation", True):  # simulation=false
                config_path = config["config_path"]
                if os.path.exists(config_path):
                    real_tool_config_paths.append(config_path)
                else:
                    logging.warning(f"Config file not found: {config_path}")

        # 使用新的配置加载方式
        for config_path in real_tool_config_paths:
            try:
                server_config = load_server_configs(Path(config_path))
                real_tool_configs.extend(server_config)
                logging.info(f"Loaded server configs from {config_path}")
            except Exception as e:
                logging.error(f"Error loading config from {config_path}: {e}")

        if real_tool_configs:
            try:
                self.real_server_manager: MultiServerManager = MultiServerManager(
                    real_tool_configs
                )

                # 尝试连接所有服务器
                all_tools = await self.real_server_manager.connect_all_servers()

                # 检查是否有工具被发现
                if all_tools:
                    self._real_tools_loaded = True
                    logging.info(f"Loaded {len(real_tool_configs)} real MCP servers with {len(all_tools)} tools")
                else:
                    logging.warning(f"Connected to {len(real_tool_configs)} servers but no tools discovered")
                    self._real_tools_loaded = True  # 仍然标记为已加载，但可能有连接问题

            except Exception as e:
                logging.error(f"Failed to load real MCP servers: {e}")
                logging.error(f"Real tool configs attempted: {len(real_tool_configs)}")
                self.real_server_manager = None

    async def _call_real_tool(self, tool_key: str, parameters: Dict[str, Any]) -> Any:
        """调用真实的 MCP 工具

        Args:
            tool_key: 工具键
            parameters: 工具参数

        Returns:
            工具调用结果
        """
        await self._ensure_real_tools_loaded()

        if not self.real_server_manager:
            raise RealToolError("Real server manager not available")

        print(f"Calling real tool: {tool_key}")

        try:
            result = await self.real_server_manager.call_tool(
                tool_name=tool_key, arguments=parameters, use_cache=False
            )
            return result
        except Exception as e:
            logging.error(f"Error calling real tool {tool_key}: {e}")
            raise RealToolError(f"Real tool call failed: {str(e)}")

    async def _call_fake_tool(self, tool_key: str, parameters: Dict[str, Any]) -> Any:
        """调用模拟工具

        Args:
            tool_key: 工具键
            parameters: 工具参数

        Returns:
            工具调用结果
        """
        

        return await call_fake_tool(tool_key, parameters, auto_build=True)

    async def call_tool(
        self,
        tool_key: str,
        parameters: Dict[str, Any],
        force_real: bool = False,
        force_fake: bool = False,
    ) -> Any:
        """调用工具（自动选择真实或模拟）

        Args:
            tool_key: 工具键，格式如 "information:tushare" 或 "chat:lark-mcp"
            parameters: 工具参数
            force_real: 强制使用真实调用
            force_fake: 强制使用模拟调用

        Returns:
            工具调用结果
        """
        if force_real and force_fake:
            raise ValueError("Cannot force both real and fake calls")

        # 确定调用类型
        if force_real:
            use_real = True
        elif force_fake:
            use_real = False
        else:
            print(tool_key)
            use_real = self._should_use_real_call(tool_key)

        logging.info(
            f"Calling tool {tool_key} using {'real' if use_real else 'fake'} call"
        )

        try:
            if use_real:
                return await self._call_real_tool(tool_key, parameters)
            else:
                return await self._call_fake_tool(tool_key, parameters)
        except Exception as e:
            # 如果真实调用失败，记录错误但不抛出异常，让调用方处理
            error_msg = (
                f"Error calling {tool_key} ({'real' if use_real else 'fake'}): {str(e)}"
            )
            logging.error(error_msg)
            return {"error": error_msg, "success": False}

    async def close(self):
        """关闭连接和清理资源"""
        if self.real_server_manager:
            try:
                await self.real_server_manager.close_all_servers()
            except Exception as e:
                logging.error(f"Error closing real server manager: {e}")


# 全局实例
_real_tool_caller = None


async def get_real_tool_caller() -> ToolCaller:
    """获取全局真实工具调用器实例"""
    global _real_tool_caller
    if _real_tool_caller is None:
        _real_tool_caller = ToolCaller()
    return _real_tool_caller


async def call_real_tool(
    tool_key: str,
    parameters: Dict[str, Any],
    force_real: bool = False,
    force_fake: bool = False,
) -> Any:
    """调用工具的便捷函数

    Args:
        tool_key: 工具键
        parameters: 工具参数
        force_real: 强制使用真实调用
        force_fake: 强制使用模拟调用

    Returns:
        工具调用结果
    """
    caller = await get_real_tool_caller()
    return await caller.call_tool(tool_key, parameters, force_real, force_fake)


# 向后兼容的同步接口
def call_real_tool_sync(
    tool_key: str,
    parameters: Dict[str, Any],
    force_real: bool = False,
    force_fake: bool = False,
) -> Any:
    """同步调用工具的便捷函数（向后兼容）

    Args:
        tool_key: 工具键
        parameters: 工具参数
        force_real: 强制使用真实调用
        force_fake: 强制使用模拟调用

    Returns:
        工具调用结果
    """
    return asyncio.run(call_real_tool(tool_key, parameters, force_real, force_fake))
