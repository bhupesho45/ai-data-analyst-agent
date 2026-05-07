from db import get_connection
import pandas as pd
import matplotlib.pyplot as plt
import ast


# ==========================================
# SQL TOOL
# ==========================================
def run_sql(query: str):

    # ======================================
    # DATABASE SCHEMA
    # ======================================
    allowed_table = "sales"

    allowed_columns = [
        "id",
        "product_name",
        "category",
        "units_sold",
        "pending_orders",
        "revenue",
        "region",
        "sales_date",
        "customer_rating",
        "stock_left"
    ]

    # ======================================
    # BLOCK HALLUCINATED TABLES/COLUMNS
    # ======================================
    blocked_words = [
        "customers",
        "customer",
        "customer_id",
        "orders",
        "employees",
        "salary",
        "name",
        "users",
        "order_items",
        "products",
        "inventory"
    ]

    # Check for blocked table names (not column names)
    query_upper = query.upper()
    if "FROM" in query_upper:
        from_part = query_upper.split("FROM")[1].split()[0]
        if from_part not in ["SALES", "`SALES`"]:
            return f"""
            Invalid query detected.

            ONLY USE:

            TABLE:
            sales

            COLUMNS:
            id, product_name, category, units_sold, pending_orders, revenue, region, sales_date, customer_rating, stock_left
            """

    # ======================================
    # DB CONNECTION
    # ======================================
    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    try:
        # Clean query - remove backticks
        clean_query = query.replace("`", "").strip()
        cursor.execute(clean_query)

        result = cursor.fetchall()
        
        # Convert datetime objects to strings for JSON serialization
        for row in result:
            for key, value in row.items():
                if hasattr(value, 'strftime'):
                    row[key] = value.strftime('%Y-%m-%d')
                    
    except Exception as e:

        result = f"SQL Error: {str(e)}"

    conn.close()

    return result


# ==========================================
# PYTHON TOOL
# ==========================================
def analyze_data(data):

    try:

        # Convert string to Python object
        if isinstance(data, str):

            data = ast.literal_eval(data)

        df = pd.DataFrame(data)

        if df.empty:

            return "No data found"

        # ==================================
        # HANDLE DECIMAL OBJECTS
        # ==================================
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    df[col] = pd.to_numeric(df[col])
                except ValueError:
                    pass

        # ==================================
        # SORT BY REVENUE OR TOTAL_REVENUE
        # ==================================
        sort_col = None
        for col in ['revenue', 'total_revenue']:
            if col in df.columns:
                sort_col = col
                break

        if sort_col:
            df = df.sort_values(by=sort_col, ascending=False)

        return df.head(10).to_dict(orient="records")

    except Exception as e:

        return f"Analysis Error: {str(e)}"


# ==========================================
# PLOT TOOL
# ==========================================
def plot_data(data):

    try:

        # Convert string to Python object
        if isinstance(data, str):

            data = ast.literal_eval(data)

        df = pd.DataFrame(data)

        if df.empty:

            return "No data to plot"

        # ==================================
        # SELECT COLUMNS
        # ==================================
        x_col = df.columns[0]
        y_col = df.columns[1]

        # ==================================
        # CREATE FIGURE
        # ==================================
        plt.figure(figsize=(12, 6))

        # ==================================
        # LINE CHART
        # ==================================
        plt.plot(

            df[x_col],
            df[y_col],

            marker='o',
            linewidth=3,
            markersize=8

        )

        # ==================================
        # LABELS
        # ==================================
        plt.xlabel(
            x_col,
            fontsize=12
        )

        plt.ylabel(
            y_col,
            fontsize=12
        )

        plt.title(
            "Sales Analysis Dashboard",
            fontsize=16,
            fontweight='bold'
        )

        # ==================================
        # GRID
        # ==================================
        plt.grid(
            True,
            linestyle='--',
            alpha=0.6
        )

        # ==================================
        # ROTATE LABELS
        # ==================================
        plt.xticks(rotation=45)

        # ==================================
        # TIGHT LAYOUT
        # ==================================
        plt.tight_layout()

        # ==================================
        # SAVE CHART
        # ==================================
        plt.savefig(
            "chart.png",
            bbox_inches='tight'
        )

        plt.close()

        return "Chart created successfully"

    except Exception as e:

        return f"Plot Error: {str(e)}"