"""Resources created from an OpenAPI template keep the template's tags."""

import httpx2

from fastmcp import FastMCP
from fastmcp.server.providers.openapi.components import OpenAPIResourceTemplate
from fastmcp.server.providers.openapi.routing import MCPType, RouteMap


async def test_created_resource_keeps_template_tags():
    spec = {
        "openapi": "3.0.0",
        "info": {"title": "API", "version": "1.0.0"},
        "paths": {
            "/items/{item_id}": {
                "get": {
                    "operationId": "get_item",
                    "tags": ["route-tag"],
                    "parameters": [
                        {
                            "name": "item_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {"200": {"description": "OK"}},
                }
            }
        },
    }
    async with httpx2.AsyncClient(base_url="https://api.example.com") as client:
        server = FastMCP.from_openapi(
            openapi_spec=spec,
            client=client,
            route_maps=[
                RouteMap(
                    methods=["GET"],
                    pattern=r"^/items/\{item_id\}$",
                    mcp_type=MCPType.RESOURCE_TEMPLATE,
                    mcp_tags={"routemap-tag"},
                )
            ],
        )
        templates = await server.list_resource_templates()
        template = next(t for t in templates if isinstance(t, OpenAPIResourceTemplate))
        assert {"route-tag", "routemap-tag"} <= template.tags
        resource = await template.create_resource(
            "resource://items/1", {"item_id": "1"}
        )
        assert resource.tags == template.tags
