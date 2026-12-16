from fastmcp import FastMCP
from loguru import logger

from pystonic.common.conf import CONF, McpConfig


class MCPApp:
    def __init__(
        self,
        name: str | None = None,
        instructions: str | None = None,
        config: McpConfig | None = None,
    ) -> None:
        self.config = config or CONF.mcp
        self.app = FastMCP(
            name=name or self.config.name,
            instructions=instructions or self.config.instructions,
            version=self.config.version,
        )

        self.tool = self.app.tool

    @property
    def name(self):
        return self.app.name

    @property
    def instructions(self):
        return self.app.instructions or self.config.instructions

    @property
    def version(self):
        return self.app.version or self.config.version

    @property
    def host(self):
        return self.config.host

    @property
    def port(self):
        return self.config.port

    @property
    def transport(self):
        return self.config.transport

    def run(self):
        logger.info("starting MCP Server: {}", self.app)
        self.app.run(transport=self.transport, host=self.host, port=self.port)

    async def run_async(self):
        logger.info("starting MCP Server: {}", self.app)
        await self.app.run_async(
            transport=self.transport, host=self.host, port=self.port
        )

    async def list_tools(self):
        return await self.app.list_tools()
