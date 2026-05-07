from tools import run_sql, analyze_data, plot_data
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import re

load_dotenv()

# ==========================================
# LLM (for complex queries only)
# ==========================================
print("MODEL LOADED: llama-3.1-8b-instant")

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

# ==========================================
# SQL-FIRST MANDATORY EXECUTION
# ==========================================
def run_agent(query):
    """
    Query-Driven Approach: Parse query requirements and execute only what's asked
    """
    query_lower = query.lower().strip()
    
    # Parse query requirements
    wants_data = any(word in query_lower for word in ["show", "get", "list", "display", "top"])
    wants_analysis = any(word in query_lower for word in ["analyze", "analysis", "average", "avg", "compare", "trend", "pattern"])
    wants_plot = any(word in query_lower for word in ["chart", "plot", "graph", "visualize", "visualization"])
    
    # Extract limit if specified
    limit = 5
    match = re.search(r'top\s*(\d+)', query_lower)
    if match:
        limit = int(match.group(1))
    
    # Determine base SQL query
    sql_query = None
    if "top" in query_lower and ("product" in query_lower or "products" in query_lower):
        sql_query = f"SELECT product_name, SUM(revenue) as total_revenue FROM sales GROUP BY product_name ORDER BY total_revenue DESC LIMIT {limit}"
    elif "top" in query_lower and ("sale" in query_lower or "data" in query_lower or "revenue" in query_lower):
        sql_query = f"SELECT * FROM sales ORDER BY revenue DESC LIMIT {limit}"
    elif "total" in query_lower and ("sales" in query_lower or "revenue" in query_lower):
        sql_query = "SELECT SUM(revenue) as total_revenue FROM sales"
    elif "average" in query_lower or "avg" in query_lower:
        sql_query = "SELECT AVG(revenue) as avg_revenue FROM sales"
    elif "category" in query_lower or any(cat in query_lower for cat in ["laptop", "mobile", "tv", "phone"]):
        if "laptop" in query_lower:
            sql_query = "SELECT * FROM sales WHERE category='Laptop' ORDER BY revenue DESC"
        elif "mobile" in query_lower or "phone" in query_lower:
            sql_query = "SELECT * FROM sales WHERE category='Mobile' ORDER BY revenue DESC"
        elif "tv" in query_lower:
            sql_query = "SELECT * FROM sales WHERE category='TV' ORDER BY revenue DESC"
        else:
            sql_query = "SELECT category, SUM(revenue) as total_revenue FROM sales GROUP BY category ORDER BY total_revenue DESC"
    elif "region" in query_lower or "regional" in query_lower:
        sql_query = "SELECT region, SUM(revenue) as total_revenue, AVG(customer_rating) as avg_rating, COUNT(*) as product_count FROM sales GROUP BY region ORDER BY total_revenue DESC"
    elif "trend" in query_lower or "pattern" in query_lower:
        sql_query = "SELECT sales_date, region, category, revenue, customer_rating FROM sales ORDER BY sales_date DESC, revenue DESC"
    elif wants_data:
        sql_query = f"SELECT * FROM sales ORDER BY revenue DESC LIMIT {limit}"
    else:
        return fallback_to_agent(query)
    
    # Execute SQL
    print(f" Executing SQL: {sql_query}")
    sql_data = run_sql(sql_query)
    
    if isinstance(sql_data, str) and "SQL Error" in sql_data:
        return f" SQL Error: {sql_data}"
    
    if not sql_data:
        return " No data found in database."
    
    # Build response based on query requirements
    response_parts = []
    
    # Always show data if requested
    if wants_data:
        response_parts.append(" Data Results:")
        response_parts.append(format_simple_table(sql_data))
    
    # Add analysis if requested
    if wants_analysis:
        print(" Adding analysis...")
        analyzed_data = analyze_data(sql_data)
        if isinstance(analyzed_data, list):
            response_parts.append("\n Analysis Results:")
            response_parts.append(format_simple_table(analyzed_data))
        else:
            response_parts.append(f"\n Analysis: {analyzed_data}")
    
    # Add plot if requested
    if wants_plot:
        print(" Creating plot...")
        plot_result = plot_data(sql_data)
        if "Chart created successfully" in plot_result:
            response_parts.append("\n Chart: Successfully created visualization")
        else:
            response_parts.append(f"\n Chart Error: {plot_result}")
    
    # Special handling for single value queries (only if no other requests)
    if (wants_data or wants_analysis or wants_plot) == False:
        if "total" in query_lower and ("sales" in query_lower or "revenue" in query_lower):
            if isinstance(sql_data, list) and len(sql_data) > 0:
                total = sql_data[0].get('total_revenue', 0)
                try:
                    total_value = float(total)
                    return f" Total Revenue: ${total_value:,.2f}"
                except:
                    return f" Total Revenue: ${total}"
        
        if "average" in query_lower or "avg" in query_lower:
            if isinstance(sql_data, list) and len(sql_data) > 0:
                avg = sql_data[0].get('avg_revenue', 0)
                try:
                    avg_value = float(avg)
                    return f" Average Revenue: ${avg_value:,.2f}"
                except:
                    return f" Average Revenue: ${avg}"
    
    return "\n".join(response_parts)

def format_simple_table(data):
    """Simple, clean table formatting"""
    if not data:
        return "No data found."
    
    if isinstance(data, str):
        return data
    
    if not isinstance(data, list) or len(data) == 0:
        return "No data to display."
    
    headers = list(data[0].keys())
    table = []
    
    # Calculate column widths
    col_widths = {}
    for header in headers:
        col_widths[header] = len(header)
    
    for row in data[:10]:
        for header in headers:
            value = row.get(header, "")
            if hasattr(value, 'strftime'):
                value = value.strftime('%Y-%m-%d')
            elif header.lower() in ['revenue', 'total_revenue', 'avg_revenue']:
                try:
                    if hasattr(value, 'copy_sign'):
                        num_value = float(value)
                    else:
                        num_value = float(value)
                    value = f"${num_value:,.2f}"
                except:
                    value = str(value)
            else:
                value = str(value)
            col_widths[header] = max(col_widths[header], len(str(value)))
    
    # Add padding
    for header in headers:
        col_widths[header] += 2
    
    # Header
    header_line = "|"
    for header in headers:
        header_line += f" {header:^{col_widths[header]}} |"
    table.append(header_line)
    
    # Separator
    separator_line = "|"
    for header in headers:
        separator_line += f" {'-' * col_widths[header]} |"
    table.append(separator_line)
    
    # Data rows
    for row in data[:10]:
        data_line = "|"
        for header in headers:
            value = row.get(header, "")
            if hasattr(value, 'strftime'):
                value = value.strftime('%Y-%m-%d')
            elif header.lower() in ['revenue', 'total_revenue', 'avg_revenue']:
                try:
                    if hasattr(value, 'copy_sign'):
                        num_value = float(value)
                    else:
                        num_value = float(value)
                    value = f"${num_value:,.2f}"
                except:
                    value = str(value)
            else:
                value = str(value)
            data_line += f" {value:<{col_widths[header]}} |"
        table.append(data_line)
    
    return "\n".join(table)

def create_flow_chart(data, query):
    """Create a simple flow chart for query visualization"""
    flow_chart = []
    flow_chart.append("\n🔄 Query Processing Flow:")
    flow_chart.append("┌─────────────────────────────────┐")
    flow_chart.append("│ 📝 User Query                  │")
    query_display = query[:30] + "..." if len(query) > 30 else query
    flow_chart.append(f"│ '{query_display}'{' ' * (30 - len(query_display))}│")
    flow_chart.append("└─────────────────────────────────┘")
    flow_chart.append("               ↓")
    flow_chart.append("┌─────────────────────────────────┐")
    flow_chart.append("│ 🗄️ SQL Execution (Mandatory)   │")
    flow_chart.append("│ ✅ Data fetched from database   │")
    flow_chart.append(f"│ 📊 {len(data)} records retrieved{' ' * (19 - len(str(len(data))))}│")
    flow_chart.append("└─────────────────────────────────┘")
    flow_chart.append("               ↓")
    
    # Add tool-specific steps
    query_lower = query.lower()
    if any(word in query_lower for word in ["chart", "plot", "graph", "visualize", "visualization"]):
        flow_chart.append("┌─────────────────────────────────┐")
        flow_chart.append("│ 📈 Chart Generation            │")
        flow_chart.append("│ 🎨 Visualization created      │")
        flow_chart.append("└─────────────────────────────────┘")
        flow_chart.append("               ↓")
    elif any(word in query_lower for word in ["analyze", "analysis", "compare", "trend", "pattern"]):
        flow_chart.append("┌─────────────────────────────────┐")
        flow_chart.append("│ 📊 Data Analysis               │")
        flow_chart.append("│ 🔍 Patterns identified         │")
        flow_chart.append("└─────────────────────────────────┘")
        flow_chart.append("               ↓")
    
    flow_chart.append("┌─────────────────────────────────┐")
    flow_chart.append("│ 📤 Results Displayed           │")
    flow_chart.append("│ ✅ Query completed successfully│")
    flow_chart.append("└─────────────────────────────────┘")
    
    return "\n".join(flow_chart)

def fallback_to_agent(query):
    """Fallback to LangChain agent for complex queries"""
    try:
        from langchain.agents import create_react_agent, AgentExecutor, Tool
        from langchain_core.prompts import PromptTemplate
        
        # Simple agent for complex queries only
        tools = [
            Tool(name="SQL Tool", func=run_sql, description="Execute SQL queries"),
            Tool(name="Python Tool", func=analyze_data, description="Analyze data"),
            Tool(name="Plot Tool", func=plot_data, description="Create charts")
        ]
        
        prompt = PromptTemplate.from_template("""
        You are an AI Data Analyst. Database: sales table (id, product_name, category, units_sold, pending_orders, revenue, region, sales_date, customer_rating, stock_left).
        
        Available tools: {tools}
        Tool names: {tool_names}
        
        Use this format:
        Thought: [reasoning]
        Action: [tool name]
        Action Input: [input]
        Observation: [result]
        Final Answer: [final answer]
        
        {agent_scratchpad}
        """)
        
        agent = create_react_agent(llm, tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=False,
            max_iterations=6,  # Increased iterations for complex queries
            max_execution_time=45,  # Increased timeout for complex queries
            handle_parsing_errors=True
        )
        
        response = agent_executor.invoke({"input": query})
        return response["output"]
        
    except Exception as e:
        return f"Complex query processing failed: {str(e)}. Try simpler query like 'Show top 5 products'"