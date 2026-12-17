import asyncio

from pystonic.mcp.app import MCPApp
from pystonic.mcp.utils import register_to_nacos
from pystonic.infra.node.system import partitions, disk_usage

APP = MCPApp()



@APP.tool()
def get_disk_partitions(all_device = False):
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
    # await register_to_nacos(APP)
    await APP.run_async()


if __name__ == "__main__":
    asyncio.run(main())
