const https = require('https');
const readline = require('readline');

const MCP_SERVER_URL = 'us-west1-ai-vertex-claude-code.cloudfunctions.net';
const MCP_SERVER_PATH = '/bigquery-mcp-server';

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', async (line) => {
  try {
    const request = JSON.parse(line);
    
    if (request.method === 'initialize') {
      console.log(JSON.stringify({
        jsonrpc: '2.0',
        id: request.id,
        result: {
          protocolVersion: '2024-11-05',
          capabilities: {
            tools: {}
          },
          serverInfo: {
            name: 'bigquery-sap-mcp',
            version: '1.0.0'
          }
        }
      }));
    }
    else if (request.method === 'tools/list') {
      console.log(JSON.stringify({
        jsonrpc: '2.0',
        id: request.id,
        result: {
          tools: [
            {
              name: 'query_bigquery',
              description: 'Execute a SQL query on the BigQuery cortex_sap_reporting dataset',
              inputSchema: {
                type: 'object',
                properties: {
                  query: {
                    type: 'string',
                    description: 'SQL query to execute'
                  }
                },
                required: ['query']
              }
            },
            {
              name: 'list_tables',
              description: 'List all tables in the cortex_sap_reporting dataset',
              inputSchema: {
                type: 'object',
                properties: {}
              }
            },
            {
              name: 'describe_table',
              description: 'Get schema information for a specific table',
              inputSchema: {
                type: 'object',
                properties: {
                  table_name: {
                    type: 'string',
                    description: 'Name of the table to describe'
                  }
                },
                required: ['table_name']
              }
            }
          ]
        }
      }));
    }
    else if (request.method === 'tools/call') {
      const toolName = request.params.name;
      const args = request.params.arguments || {};
      
      let action;
      if (toolName === 'query_bigquery') {
        action = 'query';
      } else if (toolName === 'list_tables') {
        action = 'list_tables';
      } else if (toolName === 'describe_table') {
        action = 'describe_table';
      }
      
      const postData = JSON.stringify({
        action: action,
        ...args
      });
      
      const options = {
        hostname: MCP_SERVER_URL,
        path: MCP_SERVER_PATH,
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Content-Length': Buffer.byteLength(postData)
        }
      };
      
      const req = https.request(options, (res) => {
        let data = '';
        
        res.on('data', (chunk) => {
          data += chunk;
        });
        
        res.on('end', () => {
          try {
            const result = JSON.parse(data);
            console.log(JSON.stringify({
              jsonrpc: '2.0',
              id: request.id,
              result: {
                content: [
                  {
                    type: 'text',
                    text: JSON.stringify(result, null, 2)
                  }
                ]
              }
            }));
          } catch (e) {
            console.log(JSON.stringify({
              jsonrpc: '2.0',
              id: request.id,
              error: {
                code: -32603,
                message: `Failed to parse response: ${e.message}`
              }
            }));
          }
        });
      });
      
      req.on('error', (e) => {
        console.log(JSON.stringify({
          jsonrpc: '2.0',
          id: request.id,
          error: {
            code: -32603,
            message: `Request failed: ${e.message}`
          }
        }));
      });
      
      req.write(postData);
      req.end();
    }
  } catch (e) {
    console.log(JSON.stringify({
      jsonrpc: '2.0',
      id: 1,
      error: {
        code: -32700,
        message: `Parse error: ${e.message}`
      }
    }));
  }
});