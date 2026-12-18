import asyncio

from loguru import logger
from maintainer.ai.model.nacos_mcp_info import (
    McpEndpointSpec,
    McpServerBasicInfo,
    McpServerRemoteServiceConfig,
    McpTool,
    McpToolSpecification,
)
from maintainer.ai.model.registry_mcp_info import ServerVersionDetail
from maintainer.ai.nacos_mcp_service import NacosAIMaintainerService
from maintainer.common.ai_maintainer_client_config_builder import (
    AIMaintainerClientConfigBuilder,
)
from v2.nacos import ClientConfigBuilder, NacosNamingService, RegisterInstanceParam

from pystonic.common.conf import CONF, NacosConfig
from pystonic.infra.nacos.objects import NacosMcpServer

TRANSPORT_MAP = {
    "stdio": "stdio",
    "sse": "mcp-sse",
    "streamable-http": "mcp-streamable",
}


class NacosService:
    def __init__(self, conf: NacosConfig | None = None):
        self.conf = conf or CONF.nacos
        self.ai_client_config = (
            AIMaintainerClientConfigBuilder()
            .server_address(self.conf.server_addr)
            .username(self.conf.username)
            .password(self.conf.password.get_secret_value())
            .log_level(self.conf.log_level.upper())
            .app_conn_labels({})
            .build()
        )

        self.client_config = (
            ClientConfigBuilder()
            .namespace_id(self.conf.namespace)
            .server_address(self.conf.server_addr)
            .username(self.conf.username)
            .password(self.conf.password.get_secret_value())
            .log_level(self.conf.log_level.upper())
            .app_conn_labels({})
            .build()
        )

    async def register_mcp_server(self, mcp_server: NacosMcpServer):
        service_name = f"{mcp_server.name}::{mcp_server.version}"
        endpoint_spec = McpEndpointSpec(
            type="REF",
            data={
                "serviceName": service_name,
                "groupName": self.conf.group_name,
                "namespaceId": self.conf.namespace,
            },
        )

        mcp_service = await NacosAIMaintainerService.create_mcp_service(
            self.ai_client_config
        )
        naming_service = await NacosNamingService.create_naming_service(
            self.client_config
        )

        server_basic_info = McpServerBasicInfo(
            name=mcp_server.name,
            versionDetail=ServerVersionDetail(version=mcp_server.version),
            description=mcp_server.instructions or mcp_server.name,
            protocol=mcp_server.protocol,
            frontProtocol=mcp_server.protocol,
            remoteServerConfig=McpServerRemoteServiceConfig(exportPath="/mcp"),
        )

        mcp_tool_specification = McpToolSpecification(
            tools=[
                McpTool(
                    name=tool.name,
                    description=tool.description,
                    inputSchema=tool.inputSchema,
                    # outputSchema=tool.output_schema,
                )
                for tool in mcp_server.tools
            ]
        )

        mcp_service_detail = None
        try:
            mcp_service_detail = await mcp_service.get_mcp_server_detail(
                self.conf.namespace, mcp_server.name, mcp_server.version
            )
        except Exception as e:  # noqa: BLE001
            logger.warning("get mcp server detail failed: {}", e)
        else:
            logger.info("mcp_service_detail: {}", mcp_service_detail.model_dump_json())

        if mcp_service_detail:
            logger.info(
                "mcp service exists, detail {}", mcp_service_detail.model_dump_json()
            )
            logger.info("update mcp server: {}")
            await mcp_service.update_mcp_server(
                naming_service.namespace_id,
                mcp_server.name,
                True,
                server_basic_info,
                mcp_tool_specification,
                endpoint_spec,
            )
        else:
            logger.info("create mcp server: {}", mcp_server.name)
            await mcp_service.create_mcp_server(
                naming_service.namespace_id,
                mcp_server.name,
                server_basic_info,
                mcp_tool_specification,
                endpoint_spec,
            )

        register_instance_param = RegisterInstanceParam(
            group_name=self.conf.group_name,
            service_name=service_name,
            ip=mcp_server.ip,
            port=mcp_server.port,
            ephemeral=True,
            metadata={"source": f"pystonic-mcp-{mcp_server.version}"},
        )
        logger.info("register instance: {}", register_instance_param.model_dump_json())
        await naming_service.register_instance(request=register_instance_param)

        logger.info("subscribe ...")
        asyncio.create_task(self._subscribe(mcp_service, mcp_server.name, mcp_server.version))

    async def _subscribe(
        self, mcp_service: NacosAIMaintainerService, name: str, version: str
    ):
        while True:
            try:
                await asyncio.sleep(30)
            except TimeoutError:
                logger.debug("Timeout occurred")
            except asyncio.CancelledError:
                return
            try:
                server_detail_info = await mcp_service.get_mcp_server_detail(
                    self.conf.namespace, name, version
                )
                logger.info(
                    "mcp server detail: {}", server_detail_info.model_dump_json()
                )
            except Exception as e:  # noqa: BLE001
                logger.error("get mcp server detail failed: {}", e)
