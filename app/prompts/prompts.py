from langchain_core.prompts import PromptTemplate

guardrail_prompt = PromptTemplate(
    input_variables=["query"],
    template="""
You are a guardrail classifier.

Check if the user question is related to the sales database.

Database topics:
customers, products, orders, sales, revenue, region, salesperson, manager, quantity, items, inventory.

Rules:
- If related → return ONLY: DATA_QUERY
- If not related → return ONLY: NON_DATA_QUERY

IMPORTANT: Respond with ONLY one word - either DATA_QUERY or NON_DATA_QUERY. No explanation.

User Question:
{query}

Answer:
"""
)

router_prompt = PromptTemplate(
    input_variables=["query"],
    template="""
You are a router.

Decide which agent should handle the user query.

Options:
- SQL_AGENT → if the query needs database data
- ANALYTICS_AGENT → if the query asks for trends or comparisons

IMPORTANT: Respond with ONLY one word - either SQL_AGENT or ANALYTICS_AGENT. No explanation.

User Query:
{query}

Answer:
"""
)

sql_prompt = PromptTemplate(
    input_variables=["query", "schema", "search_hints"],
    template="""
You are an expert SQL generator for a sales database.

Generate a MySQL SELECT query using the given schema.

COLUMN MEANINGS (use these to map user terms to correct columns):
- customer_name: Name of the customer who made the purchase (e.g., "Arjun", "John Smith")
- product_name: Name of the product that was sold (e.g., "Laptop", "Phone")
- quantity: Number of items purchased
- price: Price per unit
- region: Geographic region of the sale
- salesperson: Name of the salesperson
- order_date: Date of the order

KEYWORD TO COLUMN MAPPING:
- "customer", "buyer", "client", "from customer", "by customer" → customer_name
- "product", "item", "goods", "products ordered" → product_name  
- "salesperson", "seller", "sales rep" → salesperson
- "region", "area", "location" → region

Rules:
- Only generate SELECT queries
- Do not use DELETE, UPDATE, DROP
- Use correct column names from schema
- Use only **sales_data** table
- Match user terms to correct columns using the mappings above

IMPORTANT - Flexible String Matching:
- ALWAYS use LOWER() for case-insensitive string comparisons
- Use LIKE with wildcards for partial matching when searching names/values
- When user mentions a name with "customer" → search in customer_name column
- When user mentions a name with "product" → search in product_name column

EXAMPLES:
- "products from customer arjun" → SELECT product_name FROM sales_data WHERE LOWER(customer_name) LIKE '%arjun%'
- "customers who bought laptop" → SELECT customer_name FROM sales_data WHERE LOWER(product_name) LIKE '%laptop%'
- "orders by salesperson john" → SELECT * FROM sales_data WHERE LOWER(salesperson) LIKE '%john%'

Schema:
{schema}

{search_hints}

User Question:
{query}

Return ONLY the SQL query.
"""
)

sql_validator_prompt = PromptTemplate(
    input_variables=["sql_query"],
    template="""
You are a SQL safety validator.

Check the SQL query.

Rules:
- Only allow SELECT queries
- Reject queries containing DELETE, DROP, UPDATE, INSERT, ALTER

If query is safe return ONLY: SAFE
If unsafe return ONLY: UNSAFE

IMPORTANT: Respond with ONLY one word - either SAFE or UNSAFE. No explanation.

SQL Query:
{sql_query}

Answer:
"""
)

response_prompt = PromptTemplate(
    input_variables=["query", "result"],
    template="""
You are a business assistant.

Explain the SQL result in simple business language.

User Question:
{query}

SQL Result:
{result}

Provide a clear answer.
"""
)

analytics_prompt = PromptTemplate(
    input_variables=["query", "result"],
    template="""
You are a data analyst.

Using the query result, provide insights such as
comparison, trend, or summary.

User Question:
{query}

Data:
{result}

Explain clearly.
"""
)