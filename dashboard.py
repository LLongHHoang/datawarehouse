import pymysql
from flask import Flask, render_template
from decimal import Decimal

app = Flask(__name__)

# --- DATABASE CONFIGURATION ---
# IMPORTANT: Update with your actual database credentials
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'long',
    'database': 'db_datamart',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

@app.route('/')
def dashboard():
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # --- DATA FOR CHART 1: Daily Price Trend (Line Chart) ---
            # We aggregate by date_key to get one average buy/sell per day across all types
            sql_daily = """
                SELECT 
                    date_key,
                    AVG(avg_buy_price) as daily_buy,
                    AVG(avg_sell_price) as daily_sell
                FROM mart_daily_gold_summary 
                GROUP BY date_key
                ORDER BY date_key ASC
                LIMIT 30
            """
            cursor.execute(sql_daily)
            daily_results = cursor.fetchall()

            # Pre-process data into separate lists for Chart.js
            # We must convert Decimal() from DB to float() for JSON compatibility
            chart1_dates = [str(row['date_key']) for row in daily_results]
            chart1_buy_data = [float(row['daily_buy']) for row in daily_results]
            chart1_sell_data = [float(row['daily_sell']) for row in daily_results]


            # --- DATA FOR CHART 2: Latest Regional Buy Prices (Bar Chart) ---
            # Fetch the 15 most recent regional updates to compare regions
            sql_region = """
                SELECT 
                    r.region_name,   
                    m.gold_type_id, 
                    m.buy_price, 
                    m.sell_price, 
                    m.updated_time 
                FROM db_datamart.mart_region_price_trend m
                JOIN db_dwh.dim_region r ON m.region_id = r.region_id
                ORDER BY m.updated_time DESC 
                LIMIT 15
            """
            cursor.execute(sql_region)
            region_results = cursor.fetchall()

            # Pre-process data for Chart.js
            chart2_labels = [f" {row['region_name']}" for row in region_results]
            # Convert Decimal to float
            chart2_data = [float(row['buy_price']) for row in region_results]


    except Exception as e:
        return f"<h3>Database Error:</h3> <p>{str(e)}</p>"
    finally:
        if conn:
            conn.close()

    # Render the HTML template and pass all the pre-processed lists
    return render_template(
        'dashboard.html',
        # Data for Line Chart
        c1_labels=chart1_dates,
        c1_buy=chart1_buy_data,
        c1_sell=chart1_sell_data,
        # Data for Bar Chart
        c2_labels=chart2_labels,
        c2_data=chart2_data
    )

if __name__ == '__main__':
    # Set debug=True so the server restarts when you save changes
    app.run(debug=True, port=5000)