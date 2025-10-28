import functions_framework
from flask import Request
import json
from datetime import date, time, datetime
from decimal import Decimal
from server import get_bigquery_client, PROJECT_ID, DATASET_ID

def serialize_bigquery_value(value):
    """Convert BigQuery values to JSON-serializable format"""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    elif isinstance(value, time):
        return value.isoformat()
    elif isinstance(value, Decimal):
        return float(value)
    elif isinstance(value, bytes):
        return value.decode('utf-8')
    return value

@functions_framework.http
def bigquery_mcp_handler(request: Request):
    """HTTP Cloud Function entry point for MCP BigQuery server"""
    
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Max-Age': '3600'
        }
        return ('', 204, headers)
    
    # Set CORS headers for main request
    headers = {
        'Access-Control-Allow-Origin': '*'
    }
    
    try:
        request_json = request.get_json(silent=True)
        
        if not request_json or 'action' not in request_json:
            return (json.dumps({"error": "Missing 'action' in request"}), 400, headers)
        
        action = request_json['action']
        client = get_bigquery_client()
        
        if action == 'list_tables':
            dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
            tables = client.list_tables(dataset_ref)
            table_list = [table.table_id for table in tables]
            return (json.dumps({"tables": table_list}), 200, headers)
        
        elif action == 'describe_table':
            table_name = request_json.get('table_name')
            if not table_name:
                return (json.dumps({"error": "Missing 'table_name'"}), 400, headers)
            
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
            return (json.dumps(schema_info), 200, headers)
        
        elif action == 'query':
            query = request_json.get('query')
            if not query:
                return (json.dumps({"error": "Missing 'query'"}), 400, headers)
            
            query_job = client.query(query)
            results = query_job.result()
            
            rows = []
            for row in results:
                row_dict = {}
                for key, value in row.items():
                    row_dict[key] = serialize_bigquery_value(value)
                rows.append(row_dict)
            
            return (json.dumps({"results": rows, "row_count": len(rows)}), 200, headers)
        
        else:
            return (json.dumps({"error": f"Unknown action: {action}"}), 400, headers)
            
    except Exception as e:
        return (json.dumps({"error": str(e)}), 500, headers)