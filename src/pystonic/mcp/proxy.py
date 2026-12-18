from fastmcp.server import create_proxy
from loguru import logger

from pystonic.common.conf import McpConfig
from pystonic.infra.nacos.objects import McpTool, NacosMcpServer
from pystonic.infra.nacos.service import NacosService
from pystonic.utils.system import get_first_non_loopback_ip


class NacosMCPProxy:
    def __init__(self, conf: McpConfig):
        self.conf = conf
        if not self.conf.proxy or not self.conf.proxy.target:
            raise ValueError("proxy target is required")
        self.backend = create_proxy(
            self.conf.proxy.target,
            name=self.conf.name,
            version=conf.version,
            client_log_level=self.conf.proxy.client_log_level,
        )
        self.nacos_manager = NacosService()

    async def async_run(self):
        logger.info("load tools of MCP backend ...")
        tools = await self.backend.list_tools()
        logger.info("found {} tool(s)", len(tools))

        ip = (
            get_first_non_loopback_ip()
            if self.conf.host == "0.0.0.0"  # nosec B104 - 与配置的默认监听地址保持一致
            else self.conf.host
        )
        if not ip:
            raise ValueError("No non-loopback IP found")

        await self.nacos_manager.register_mcp_server(
            NacosMcpServer(
                ip=ip,
                port=self.conf.port,
                name=self.conf.name,
                version=self.conf.version,
                transport=self.conf.transport,
                tools=[
                    McpTool(
                        name=x.name, description=x.description, inputSchema=x.parameters
                    )
                    for x in tools
                ],
                instructions=self.conf.instructions,
            )
        )

        await self.backend.run_http_async(
            transport="streamable-http", host=self.conf.host, port=self.conf.port
        )
