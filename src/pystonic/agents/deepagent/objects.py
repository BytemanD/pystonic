import getpass
from pathlib import Path
from typing import Literal

from langchain.messages import ToolMessage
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


# Example:
# 'event': 'tool-started',
# 'tool_call_id': 'call_d025b5e1ce4043fa996303d5',
# 'tool_name': 'get_disk_partitions',
# 'input': {'all_device': 'false'}

# 'event': 'tool-finished',
# 'tool_call_id': 'call_d025b5e1ce4043fa996303d5',
# 'output': ToolMessage(
#       content=[
#           {
#               'type': 'text',
#               'text': '[{"device":"C:\\\\","mountpoint":"C:\\\\","fstype":"NTFS","opts":"rw,fixed","usage":{"total":113868009472,"used":74920177664,"free":38947831808,"percent":65.8}},{"device":"D:\\\\","mountpoint":"D:\\\\","fstype":"NTFS","opts":"rw,fixed","usage":{"total":139585384448,"used":32651259904,"free":106934124544,"percent":23.4}}]',
#               'id': 'lc_cdfd2b3d-30f7-471f-9861-d1d8cec704d9'
#           }
#       ],
#       name='get_disk_partitions',
#       id='lc_cb24c06d-abaa-4d25-a0e0-4dcdfc57d1ad',
#       tool_call_id='call_d025b5e1ce4043fa996303d5',
#       artifact={'structured_content': {'result': [{'device': 'C:\\', 'mountpoint': 'C:\\', 'fstype': 'NTFS', 'opts': 'rw,fixed', 'usage': {'total': 113868009472, 'used': 74920177664, 'free': 38947831808, 'percent': 65.8}}, {'device': 'D:\\', 'mountpoint': 'D:\\', 'fstype': 'NTFS', 'opts': 'rw,fixed', 'usage': {'total': 139585384448, 'used': 32651259904, 'free': 106934124544, 'percent': 23.4}}
#       ]}})}}


class ToolsEvent(BaseModel):
    event: str
    tool_call_id: str
    tool_name: str | None = None
    input: dict | None = None
    output: ToolMessage | None = None

    def is_started(self):
        return self.event == "tool-started"

    def is_finished(self):
        return self.event == "tool-finished"

    def name(self):
        if self.tool_name:
            return self.tool_name
        elif self.is_finished():
            return self.output and self.output.name

    def output_content(self):
        if not self.output:
            return ""
        return self.output.content


class MessagesEvent(BaseModel):
    content: str | None = None
    additional_kwargs: dict | None = None

    response_metadata: dict | None = None
    tool_calls: list[dict] | None = None
    usage_metadata: dict | None = None

    @property
    def reasoning_content(self):
        return self.additional_kwargs and self.additional_kwargs.get(
            "reasoning_content"
        )

    @property
    def finish_reason(self):
        return self.response_metadata and self.response_metadata.get(
            "finish_reason`"
        )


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

    username: str = ""

    def add_tookkits(self, *toolkits: BaseToolkit):
        for toolkit in toolkits:
            self.tools.extend(toolkit.get_tools())

    async def add_mcps(self, *mcps: MCP):
        self.tools.extend(await get_tools([x for x in mcps]))
