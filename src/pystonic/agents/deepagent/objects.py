from pathlib import Path
from typing import Literal

from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import BaseModel

from pystonic.agents.deepagent.tools.mcp import MCP, get_tools
from pystonic.common.conf import CONF, LLMProviderConfig
from pystonic.utils.system import home_path


class Message(BaseModel):
    id: str
    type: Literal["human", "ai"]
    content: str | None = None
    thinking: str | None = None
    response_metadata: dict | None = None
    usage_metadata: dict | None = None


class RuntimeContext(BaseModel):
    providers: dict[str, LLMProviderConfig]
    temperature: float | None = None

    system_prompt: str = CONF.agent.system_prompt
    tools: list[BaseTool] = []

    # 记录每轮会话选择的模型
    selected_model: str = ""

    workspace: Path = home_path()
    # permission
    allow_outside_workspace: bool = False

    def add_tookkits(self, *toolkits: BaseToolkit):
        for toolkit in toolkits:
            self.tools.extend(toolkit.get_tools())

    async def add_mcps(self, *mcps: MCP):
        self.tools.extend(await get_tools([x for x in mcps]))
