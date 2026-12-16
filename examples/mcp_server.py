import asyncio
import json
from loguru import logger
import psutil
from pydantic import TypeAdapter

from pystonic.mcp.app import MCPApp
from pystonic.mcp.utils import register_to_nacos
from pystonic.infra.node.system import Disk, partitions, disk_usage

APP = MCPApp(name="local-disk-tools", instructions="本地disk工具")


@APP.tool()
def get_disk_partitions(all_device=False) -> list[dict]:
    """获取磁盘分区信息

    Args:
        all_device: False 表示仅物理设备

    Returns:
        list[Disk]: 分区列表
    """
    # return partitions(all_device=all_device)
    logger.info('1111111111')

    adapter = TypeAdapter(list[Disk])
    return adapter.dump_python(partitions(all_device=all_device), mode='json')


@APP.tool()
def get_disk_usage(mountpoint: str) -> dict:
    """获取磁盘Usage

    Args:
        mountpoint: 挂载点

    Returns:
        DiskUsage: 磁盘Usage
    """
    logger.info('222222222222: {}', mountpoint)

    return disk_usage(mountpoint=mountpoint).model_dump(mode='json')


async def main():
    await register_to_nacos(APP)
    await APP.run_async()


if __name__ == "__main__":
    asyncio.run(main())
