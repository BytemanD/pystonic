from maintainer.ai.model.nacos_mcp_info import McpTool
from pydantic import BaseModel

TRANSPORT_MAP = {
    "stdio": "stdio",
    "sse": "mcp-sse",
    "streamable-http": "mcp-streamable",
}


class NacosMcpServer(BaseModel):
    ip: str
    port: int
    name: str
    version: str = '1.0.0'
    instructions: str | None = None
    transport: str = 'streamable-http'
    metadata: dict[str, str] = {}

    tools: list[McpTool] = []

    @property
    def protocol(self):
        prot = TRANSPORT_MAP.get(self.transport)
        if not prot:
            raise RuntimeError(f"invalid transport: {self.transport}")
        return prot
