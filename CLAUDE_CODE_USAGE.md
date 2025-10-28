\# Using Claude Code with BigQuery SAP Data



\## Quick Start



Your MCP server is configured and ready to use!



\### Basic Commands



Start Claude Code in any directory:

```cmd

C:\\Users\\jdelv\\AppData\\Roaming\\npm\\claude.cmd

```



Or use the short alias if you add it to PATH:

```cmd

claude

```



\### MCP Server Management



List configured servers:

```cmd

claude mcp list

```



Check server health:

```cmd

claude mcp list

```



Remove a server:

```cmd

claude mcp remove bigquery-sap

```



Re-add the server if needed:

```cmd

claude mcp add bigquery-sap node C:\\dev\\mcp-bigquery-server\\mcp\_wrapper.js

```



\## Example Prompts for Data Analysis



\### List Available Tables

```

"Show me all tables in the BigQuery dataset"

```



\### Get Table Schema

```

"Describe the structure of the SalesOrders table"

```



\### Query Data

```

"Query the AccountingDocuments table and show the total transactions by month"

"Find the top 10 customers by sales value from the SalesOrders table"

"Analyze inventory trends from the StockMonthlySnapshots table"

```



\### Complex Analysis

```

"Create a sales pipeline analysis using SalesOrders and show conversion rates"

"Calculate days payable outstanding by vendor from AccountsPayable"

"Generate a financial statement summary from the financial\_statement table"

```



\## Available MCP Tools



1\. \*\*list\_tables\*\* - Lists all 115 tables in cortex\_sap\_reporting

2\. \*\*describe\_table\*\* - Shows schema for any table

3\. \*\*query\_bigquery\*\* - Executes any SQL query



\## Key Tables in Your Dataset



\*\*Financial:\*\*

\- AccountingDocuments (26,695 rows)

\- BalanceSheet

\- ProfitAndLoss

\- financial\_statement



\*\*Sales:\*\*

\- SalesOrders (10,374 rows)

\- Billing

\- OrderToCash



\*\*Inventory:\*\*

\- StockMonthlySnapshots

\- StockWeeklySnapshots

\- InventoryByPlant



\*\*Master Data:\*\*

\- CustomersMD

\- MaterialsMD

\- VendorsMD



\## Tips for Best Results



1\. \*\*Be specific\*\* about which table to query

2\. \*\*Mention the MCP server\*\* in your prompt when starting a new session

3\. \*\*Ask for analysis\*\*, not just raw data

4\. \*\*Combine multiple tables\*\* for comprehensive insights



\## Troubleshooting



If MCP server shows as disconnected:

```cmd

claude mcp list

```



If you see "Not Connected", restart Claude Code or check that the wrapper script exists:

```cmd

node C:\\dev\\mcp-bigquery-server\\mcp\_wrapper.js

```



\## Remote MCP Server



Your data is also available via HTTP at:

```

https://us-west1-ai-vertex-claude-code.cloudfunctions.net/bigquery-mcp-server

```



This can be called directly from other applications or scripts.

