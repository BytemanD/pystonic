from pystonic.mcp.app import MCPApp
from pystonic.mcp.nacos_manager import NacosMcpManager


async def register_to_nacos(mcp_app: MCPApp):
    manager = NacosMcpManager()
    await manager.register_mcp_to_nacos(mcp_app)
