import os
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
from google.cloud import bigquery

# Initialize BigQuery client
PROJECT_ID = os.getenv("GCP_PROJECT_ID", "ai-vertex-claude-code")
DATASET_ID = os.getenv("DATASET_ID", "cortex_sap_reporting")

app = Server("bigquery-mcp-server")

def get_bigquery_client():
    """Initialize and return BigQuery client"""
    return bigquery.Client(project=PROJECT_ID)

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="query_bigquery",
            description="Execute a SQL query on BigQuery dataset. Returns query results as JSON.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "SQL query to execute on the BigQuery dataset"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="list_tables",
            description="List all tables in the cortex_sap_reporting dataset",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="describe_table",
            description="Get schema information for a specific table",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Name of the table to describe"
                    }
                },
                "required": ["table_name"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    try:
        client = get_bigquery_client()
        
        if name == "list_tables":
            dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
            tables = client.list_tables(dataset_ref)
            table_list = [table.table_id for table in tables]
            return [TextContent(
                type="text",
                text=json.dumps({"tables": table_list}, indent=2)
            )]
        
        elif name == "describe_table":
            table_name = arguments.get("table_name")
            table_ref = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
            table = client.get_table(table_ref)
            
            schema_info = {
                "table": table_name,
                "num_rows": table.num_rows,
                "schema": [
                    {
                        "name": field.name,
                        "type": field.field_type,
                        "mode": field.mode
                    }
                    for field in table.schema
                ]
            }
            return [TextContent(
                type="text",
                text=json.dumps(schema_info, indent=2)
            )]
        
        elif name == "query_bigquery":
            query = arguments.get("query")
            query_job = client.query(query)
            results = query_job.result()
            
            rows = []
            for row in results:
                rows.append(dict(row))
            
            return [TextContent(
                type="text",
                text=json.dumps({"results": rows, "row_count": len(rows)}, indent=2)
            )]
        
        else:
            return [TextContent(
                type="text",
                text=json.dumps({"error": f"Unknown tool: {name}"})
            )]
            
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({"error": str(e)})
        )]

if __name__ == "__main__":
    import asyncio
    import mcp.server.stdio
    
    async def main():
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options()
            )
    
    asyncio.run(main())