import asyncio
import uuid

from pystonic.mcp.app import MCPApp
from pystonic.mcp.utils import register_to_nacos


APP = MCPApp()


@APP.tool()
def make_trace_id(prefix: str | None = "") -> str:
    """生成Trace id

    Args:
        prefix: 前缀

    Returns:
        str: Trace id.
    """
    return f"{prefix}{uuid.uuid4()}"


async def main():
    await register_to_nacos(APP)
    await APP.run_async()


if __name__ == "__main__":
    asyncio.run(main())
