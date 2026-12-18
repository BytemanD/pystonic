import asyncio

from pystonic.infra.nacos.objects import McpTool, NacosMcpServer
from pystonic.infra.nacos.service import NacosService
from pystonic.infra.node.system import disk_usage, partitions
from pystonic.mcp.app import MCPApp

APP = MCPApp()


@APP.tool()
def get_disk_partitions(all_device=False):
    """获取磁盘分区信息

    Args:
        all_device: False 表示仅物理设备

    Returns:
        list[Disk]: 分区列表
    """

    return partitions(all_device=all_device)


@APP.tool()
def get_disk_usage(mountpoint: str):
    """获取磁盘Usage

    Args:
        mountpoint: 挂载点

    Returns:
        DiskUsage: 磁盘Usage
    """

    return disk_usage(mountpoint=mountpoint)


async def main():
    nacos_service = NacosService()
    await nacos_service.register_mcp_server(
        NacosMcpServer(
            ip=APP.host,
            port=APP.port,
            name=APP.name,
            version=APP.version,
            instructions=APP.instructions,
            transport=APP.transport,
            metadata={"source": "FastMCP"},
            tools=[
                McpTool(
                    name=x.name, description=x.description, inputSchema=x.parameters
                )
                for x in await APP.list_tools()
            ],
        )
    )
    await APP.run_async()


if __name__ == "__main__":
    asyncio.run(main())
