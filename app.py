
import streamlit as st
import pandas as pd
from streamlit_option_menu import option_menu
import sqlite3
import mysql.connector
import datetime 

# --- CONNECTION CODE HERE ---

conn = mysql.connector.connect(
    host="localhost",        # your host (e.g., localhost or IP)
   user="root",             # your MySQL username
    password="Richa@123",# your MySQL password
    database = "CM_Analysis" 
)

cursor = conn.cursor()

with st.sidebar:
    selected = option_menu("Main Menu", ["Market Overview", "Sql Query Runner", 'Top 3 Crypto Analysis'],
        icons=['house', 'gear'], menu_icon="cast", default_index=0)
if selected == "Market Overview":
    #st.write("This is my new project")
    st.title("📈 Cross Market Overview")
    st.caption("Crypto-Oil-StockMarket | SQL Powered Analytics")
    col1,col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date",datetime.date(2025,1,1))
        #st.write(start_date)
    with col2:
        end_date = st.date_input("End Date" , datetime.date(2026,1,1))
    start_date = start_date.strftime("%Y-%m-%d")
    end_date = end_date.strftime("%Y-%m-%d")
    #k1,k2,k3,k4 =st.column(4)
    btc_avg = pd.read_sql(
        f"SELECT AVG(price_usd) FROM crypto_prices WHERE Date BETWEEN '{start_date}' AND '{end_date}'", 
        conn
    ).iloc[0,0]
    oil_avg = pd.read_sql(
        f"SELECT AVG(price_usd) FROM oil_prices WHERE Date BETWEEN '{start_date}' AND '{end_date}'", 
        conn
    ).iloc[0,0]
    sp500_avg = pd.read_sql(
        f"SELECT AVG(close) FROM stock_prices WHERE Date BETWEEN '{start_date}' AND '{end_date}'", 
        conn
    ).iloc[0,0]
    nifty_avg = pd.read_sql(
          f"SELECT AVG(close) FROM stock_prices WHERE ticker = '^NSEI' AND Date BETWEEN '{start_date}' AND '{end_date}'", 
          conn
    ).iloc[0, 0]
    
#Display in columns
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("₿Bitcoin Avg", f"{btc_avg or 0:,.2f}")
    col2.metric("🛢️Oil Avg", f"{oil_avg or 0:,.2f}" if oil_avg else "N/A")
    col3.metric("📈S&P 500 Avg", f"{sp500_avg or 0:,.2f}" if sp500_avg else "N/A")
    col4.metric("₹NIFTY Avg", f"{nifty_avg or 0:,.2f}" if nifty_avg else "N/A")
    st.divider()
    st.subheader("Daily Market Snapshot") # Added missing closing quote

# Corrected SQL Query with connection and f-string
    snapshot_df = pd.read_sql(f"""
       SELECT b.Date, b.price_usd AS Bitcoin, o.price_usd AS Oil, s.close AS SP500, n.close AS NIFTY 
       FROM crypto_prices b
       LEFT JOIN oil_prices o ON b.Date = o.Date
       LEFT JOIN stock_prices s ON b.Date = s.Date 
       LEFT JOIN stock_prices n ON b.Date = n.Date AND n.ticker = '^NSEI'
       WHERE b.Date BETWEEN '{start_date}' AND '{end_date}'
       ORDER BY b.Date DESC""", conn)
    st.dataframe(snapshot_df, use_container_width=True)
    #st.subheader("Daily Market Snapshot)"
    #snapshot_df = pd.read_sql(f"""
     #   SELECT b.Date, b.Price AS Bitcoin, o.Price AS Oil, s.Close AS SP500, n.Close AS NIFTY FROM Bitcoin b
     #   LEFT JOIN Oil o ON b.Date = o.Date
      #  LEFT JOIN SP500 s ON b.Date = s.Date
      #  LEFT JOIN NIFTY n ON b.Date = n.Date
      #  WHERE b.Date BETWEEN '{start_date}' AND '{end_date}'
      #  ORDER BY b.Date DESC""")

 #   btc_avg = pd.read_sql(f"""
 #       select AVG(price_usd) from stock_prices where ticker ="^NSEI"
  #      AND date between '{start_date}' AND '{end_date}'""",conn).iloc[0,0]
        
                                   
if selected == "Sql Query Runner":
    # Selection Dropdown
    option = st.selectbox(
        "📌 Select a query",
        ("Select a query",
         "Find the top 3 cryptocurrencies by market cap",
         "List all coins where circulating supply exceeds 90% of total supply",
         "Get coins that are within 10% of their all-time-high (ATH)",
         "Find the average market cap rank of coins with volume above $1B",
         "Get the most recently updated coin",
         "Find the highest daily price of Bitcoin in the last 365 days",
         "Calculate the average daily price of Ethereum in the past 1 year",
         "Show the daily price trend of Bitcoin in January 2025. (or change the month and year according you your data)",
         "Find the coin with the highest average price over 1 year",
         "Get the % change in Bitcoin’s price between Mar 2025 and Mar 2026",
         "Find the highest oil price in the last 5 years",
         "Get the average oil price per year",
         "Show oil prices during COVID crash (March–April 2020)",
         "Find the lowest price of oil in the last 10 years",
         "Calculate the volatility of oil prices (max-min difference per year)",
         "Get all stock prices for a given ticker",
         "Find the highest closing price for NASDAQ (^IXIC)",
         "List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)",
         "Get monthly average closing price for each ticker",
         "Get average trading volume of NSEI in 2024",
         "Compare Bitcoin vs Oil average price in 2025",
         "Check if Bitcoin moves with S&P 500 (correlation idea)",
         "Compare Ethereum and NASDAQ daily prices for 2025",
         "Find days when oil price spiked and compare with Bitcoin price change",
         "Compare top 3 coins daily price trend vs Nifty (^NSEI)",
         "Compare stock prices (^GSPC) with crude oil prices on the same dates",
         "Correlate Bitcoin closing price with crude oil closing price (same date)",
         "Compare NASDAQ (^IXIC) with Ethereum price trends",
         "Join top 3 crypto coins with stock indices for 2025",
         "Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison")
    )

    # Button to execute
    if st.button("Run Query"):
        if option == "Select a query":
            st.warning("Please select a specific query first.")
        
        elif option == "Find the top 3 cryptocurrencies by market cap":
            st.write(f"**Executing:** {option}")
            df = pd.read_sql("""SELECT * FROM Cryptocurrencies ORDER BY market_cap DESC LIMIT 3""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
 ########################################################################################       
        elif option == "List all coins where circulating supply exceeds 90% of total supply":
            df = pd.read_sql("""
            SELECT id as coin,name, symbol, circulating_supply, total_supply, 
            (circulating_supply / NULLIF(total_supply, 0)) * 100 AS pct_circulating 
            FROM cryptocurrencies 
            WHERE total_supply > 0 
            AND (circulating_supply / NULLIF(total_supply, 0)) > 0.90 
            ORDER BY pct_circulating DESC
        """, con=conn)
            st.dataframe(df)
            #st.table(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get coins that are within 10% of their all-time-high (ATH)":
            df = pd.read_sql("""select * from cryptocurrencies where current_price >=(ath*0.90) AND ath >0""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the average market cap rank of coins with volume above $1B":
            df = pd.read_sql("""select *,round(avg(market_cap_rank)) as average_rank 
                            from cryptocurrencies 
                            where total_volume > 1000000000
                            group by id
                            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get the most recently updated coin":
            df = pd.read_sql("""
                SELECT * 
                FROM cryptocurrencies 
                ORDER BY date DESC 
                LIMIT 1
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the highest daily price of Bitcoin in the last 365 days":
            df = pd.read_sql("""
                SELECT date, price_usd from crypto_prices 
                where price_usd =(select MAX(price_usd) AS highest_price
                FROM crypto_prices
                WHERE coin_id = 'bitcoin'
                AND date >= DATE_SUB(CURDATE(), INTERVAL 365 DAY))
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Calculate the average daily price of Ethereum in the past 1 year":
            df = pd.read_sql("""
                SELECT AVG(price_usd) AS average_price
                FROM crypto_prices
                WHERE coin_id = 'ethereum'
                AND date >= DATE_SUB(CURDATE(), INTERVAL 365 DAY)
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option =="Show the daily price trend of Bitcoin in January 2025. (or change the month and year according you your data)":
            df = pd.read_sql("""SELECT date, price_usd 
                            FROM crypto_prices 
                            WHERE coin_id = 'bitcoin' 
                            AND date BETWEEN '2025-12-01' AND '2025-12-31'
                            ORDER BY date ASC
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the coin with the highest average price over 1 year":
            df = pd.read_sql("""
                SELECT coin_id, AVG(price_usd) AS avg_price 
                FROM crypto_prices 
                WHERE date >= DATE_SUB(CURDATE(), INTERVAL 365 DAY)
                GROUP BY coin_id
                ORDER BY avg_price DESC
                LIMIT 1
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get the % change in Bitcoin’s price between Mar 2025 and Mar 2026":
            df = pd.read_sql("""SELECT ((end_val - start_val) / start_val) * 100 AS pct_change_mar_to_mar
                            FROM (
                             SELECT 
                             -- This grabs your first available entry: 7448415.46
                              (SELECT price_usd FROM crypto_prices 
                               WHERE coin_id = 'bitcoin' AND date = '2025-03-27' LIMIT 1) AS start_val,
         
                                -- This grabs your latest entry from March 26, 2026
                                 (SELECT price_usd FROM crypto_prices WHERE coin_id = 'bitcoin' AND date = '2026-03-26' 
                                  ORDER BY date DESC LIMIT 1) AS end_val) AS data;""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the highest oil price in the last 5 years":
            df = pd.read_sql("""
                SELECT date, price_usd
                FROM oil_prices
               WHERE price_usd = (SELECT MAX(price_usd) 
                FROM oil_prices 
                WHERE date >= DATE_SUB(CURDATE(), INTERVAL 5 YEAR))
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get the average oil price per year":
            df = pd.read_sql("""
                SELECT 
                YEAR(date) AS year, 
                ROUND(AVG(price_usd), 2) AS avg_oil_price
                FROM oil_prices
                GROUP BY YEAR(date)
                ORDER BY year DESC
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Show oil prices during COVID crash (March–April 2020)":
            df = pd.read_sql("""
                SELECT date, price_usd 
                FROM oil_prices 
                WHERE date BETWEEN '2020-03-01' AND '2020-04-30'
                ORDER BY date ASC
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the lowest price of oil in the last 10 years":
            df = pd.read_sql("""
                SELECT date, price_usd
                FROM oil_prices
                WHERE price_usd = (SELECT Min(price_usd) 
                FROM oil_prices 
                WHERE date >= DATE_SUB(CURDATE(), INTERVAL 10 YEAR)
                AND price_usd > 0)
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Calculate the volatility of oil prices (max-min difference per year)":
            df = pd.read_sql("""SELECT YEAR(date) AS year,
                            MAX(price_usd) AS max_price,
                           MIN(price_usd) AS min_price,
                            (MAX(price_usd) - MIN(price_usd)) AS annual_volatility
                           FROM oil_prices
                           GROUP BY YEAR(date)
                           ORDER BY year DESC
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get all stock prices for a given ticker":
            df = pd.read_sql("""
                SELECT * 
                FROM stock_prices 
                WHERE ticker IN ('^NSEI', '^GSPC', '^IXIC')
                ORDER BY date DESC, ticker ASC
            """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find the highest closing price for NASDAQ (^IXIC)":
            df = pd.read_sql(""" select Max(close) as Highest_Price from stock_prices where ticker ="^IXIC" """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)":
            df = pd.read_sql("""select date, high ,low,(high - low) as price_diff from stock_prices where ticker ="^GSPC"
                                order by price_diff desc limit 5""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get monthly average closing price for each ticker":
            df = pd.read_sql("""SELECT ticker,
                                 MONTHNAME(date) AS month,
                                 YEAR(date) AS year,
                                 AVG(close) AS avg_monthly_close
                                 FROM stock_prices
                                 GROUP BY ticker, year, month
                                 ORDER BY ticker, year, month""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Get average trading volume of NSEI in 2024":
            df = pd.read_sql("""select avg(volume) as avg_trading_volume 
                                from stock_prices where ticker ="^NSEI" 
                                and YEAR(date) ="2024" """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Compare Bitcoin vs Oil average price in 2025":
            df = pd.read_sql("""SELECT 'Bitcoin' AS Asset, AVG(price_usd) AS Avg_Price_2025
                                FROM crypto_prices
                                WHERE coin_id = 'bitcoin' AND YEAR(date) = 2025
    
                                UNION ALL
                                SELECT 'Oil' AS Asset, AVG(price_usd) AS Avg_Price_2025
                                FROM oil_prices
                                WHERE YEAR(date) = 2025""", con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Check if Bitcoin moves with S&P 500 (correlation idea)":
            df = pd.read_sql(""" SELECT 
                                 (COUNT(*) * SUM(crypto_price * stock_close) - SUM(crypto_price) * SUM(stock_close)) / 
                                 (SQRT((COUNT(*) * SUM(crypto_price * crypto_price) - POW(SUM(crypto_price), 2)) * 
                                 (COUNT(*) * SUM(stock_close * stock_close) - POW(SUM(stock_close), 2)))) 
                                 AS Correlation_Coefficient
                                 FROM (
                                 SELECT 
                                 c.price_usd AS crypto_price, 
                                 s.close AS stock_close
                                 FROM Crypto_prices c
                                 JOIN Stock_prices s ON c.date = s.date
                                 WHERE c.coin_id = 'bitcoin' 
                                AND s.ticker = '^GSPC') AS matched_data """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Compare Ethereum and NASDAQ daily prices for 2025":
            df = pd.read_sql(""" SELECT 
                                 c.date, 
                                 c.price_usd AS eth_daily_price, 
                                 s.close AS nasdaq_daily_price
                                 FROM Crypto_prices c
                                 JOIN Stock_prices s ON c.date = s.date
                                 WHERE c.coin_id = 'ethereum' 
                                 AND s.ticker = '^IXIC'
                                 AND c.date BETWEEN '2025-01-01' AND '2025-12-31'
                                 ORDER BY c.date ASC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Find days when oil price spiked and compare with Bitcoin price change":
            df = pd.read_sql(""" SELECT o1.date,o1.price_usd AS current_oil,o2.price_usd AS prev_oil,
                                 ((o1.price_usd - o2.price_usd) / o2.price_usd * 100) AS oil_spike_pct,
                                 ((c1.price_usd - c2.price_usd) / c2.price_usd * 100) AS btc_change_pct
                                 FROM Oil_prices o1
                                 JOIN Oil_prices o2 ON o1.date = DATE_ADD(o2.date, INTERVAL 1 DAY)
                                 JOIN Crypto_prices c1 ON o1.date = c1.date
                                 JOIN Crypto_prices c2 ON o2.date = c2.date
                                 WHERE o1.price_usd > (o2.price_usd * 1.05) -- 5% Spike
                                 AND c1.coin_id = 'bitcoin'
                                 ORDER BY o1.date DESC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
            ################################################################################
        elif option == "Compare top 3 coins daily price trend vs Nifty (^NSEI)":
            df = pd.read_sql(""" SELECT 
                s.date,
                s.close AS nifty_close,
                MAX(CASE WHEN cr.market_cap_rank = 1 THEN cp.price_usd END) AS top_1_price,
                MAX(CASE WHEN cr.market_cap_rank = 2 THEN cp.price_usd END) AS top_2_price,
                MAX(CASE WHEN cr.market_cap_rank = 3 THEN cp.price_usd END) AS top_3_price
                FROM Stock_prices s
                JOIN Crypto_prices cp ON s.date = cp.date
                JOIN Cryptocurrencies cr ON cp.coin_id = cr.id
                WHERE s.ticker = '^NSEI'
                AND cr.market_cap_rank <= 3
                GROUP BY s.date, s.close
                ORDER BY s.date DESC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Compare stock prices (^GSPC) with crude oil prices on the same dates":
            df = pd.read_sql("""SELECT 
                                s.date, 
                                s.close AS sp500_close, 
                                o.price_usd AS oil_price
                                FROM Stock_prices s
                                JOIN Oil_prices o ON s.date = o.date
                                WHERE s.ticker = '^GSPC'
                                ORDER BY s.date DESC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
            ################################################################################
        elif option == "Correlate Bitcoin closing price with crude oil closing price (same date)":
            df = pd.read_sql(""" SELECT 
                            (COUNT(*) * SUM(c.price_usd * o.price_usd) - SUM(c.price_usd) * SUM(o.price_usd)) / 
                            (SQRT((COUNT(*) * SUM(POW(c.price_usd, 2)) - POW(SUM(c.price_usd), 2)) * 
                            (COUNT(*) * SUM(POW(o.price_usd, 2)) - POW(SUM(o.price_usd), 2)))) 
                            AS correlation_btc_oil
                            FROM Crypto_prices c
                            JOIN Oil_prices o ON c.date = o.date
                            WHERE c.coin_id = 'bitcoin' """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
            ################################################################################
        elif option == "Compare NASDAQ (^IXIC) with Ethereum price trends":
            df = pd.read_sql(""" SELECT 
                            s.date, 
                            s.close AS nasdaq_close, 
                            c.price_usd AS eth_price
                            FROM Stock_prices s
                            JOIN Crypto_prices c ON s.date = c.date
                            WHERE s.ticker = '^IXIC' 
                            AND c.coin_id = 'ethereum'
                            ORDER BY s.date DESC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
            ################################################################################
        elif option == "Join top 3 crypto coins with stock indices for 2025":
            df = pd.read_sql(""" SELECT 
                                 s.date, 
                                 s.ticker AS index_name, 
                                 s.close AS index_price,
                                 cr.symbol AS crypto_symbol, 
                                 cp.price_usd AS crypto_price
                                 FROM Stock_prices s
                                 JOIN Crypto_prices cp ON s.date = cp.date
                                 JOIN Cryptocurrencies cr ON cp.coin_id = cr.id
                                 WHERE s.date BETWEEN '2025-01-01' AND '2025-12-31'
                                 AND cr.market_cap_rank <= 3
                                 ORDER BY s.date ASC, s.ticker ASC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
        ################################################################################
        elif option == "Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison":
            df = pd.read_sql("""SELECT 
                                s.date, 
                                s.close AS sp500_close, 
                                o.price_usd AS oil_price, 
                                c.price_usd AS btc_price
                                FROM Stock_prices s
                                JOIN Oil_prices o ON s.date = o.date
                                JOIN Crypto_prices c ON s.date = c.date
                                WHERE s.ticker = '^GSPC' 
                                AND c.coin_id = 'bitcoin'
                                ORDER BY s.date DESC """, con=conn)
            st.dataframe(df)
            st.success("Query executed successfully!")
            
#import streamlit as st
#import pandas as pd
#import mysql.connector
#import datetime

if selected == "Top 3 Crypto Analysis":
    def get_data(query):
        conn = mysql.connector.connect(
            host="localhost", user="root", password="Richa@123", database="CM_Analysis"
        )
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    st.header("💰Top 3 Crypto Analysis")
    st.text("Daily price analysis for top cryptocurreny")

    # 1. DROPDOWN (Main Page)
    top_3_query = "SELECT symbol, id FROM Cryptocurrencies ORDER BY market_cap_rank ASC LIMIT 3"
    top_3_df = get_data(top_3_query)
    
    selected_symbol = st.selectbox("Step 1: Select Cryptocurrency", top_3_df['id'])
    
    # Get the ID string safely
    selected_coin_row = top_3_df[top_3_df['id'] == selected_symbol]
    coin_id = selected_coin_row['id'].iloc[0]

    # 2. DATE FILTERS IN COLUMNS (Main Page)
    st.write("Step 2: Select Date Range")
    col1, col2 = st.columns(2)
    
    with col1:
        start_date_val = st.date_input("Start Date", datetime.date(2025, 1, 1))
    with col2:
        end_date_val = st.date_input("End Date", datetime.date(2026, 1, 1))

    # Format dates for SQL
    start_date = start_date_val.strftime("%Y-%m-%d")
    end_date = end_date_val.strftime("%Y-%m-%d")

    # 3. MAIN QUERY
    main_query = f""" SELECT date, price_usd
                        FROM Crypto_prices
                        WHERE coin_id = '{coin_id}' 
                        AND date BETWEEN '{start_date}' AND '{end_date}'
                        ORDER BY date ASC """
    
    data = get_data(main_query)

    # 4. RESULTS
    if not data.empty:
        st.divider()
        st.subheader(f"{selected_symbol.upper()} Price Trend:")
        chart_data = data.set_index('date')
        st.line_chart(chart_data)

        st.subheader("Daily Price Data Table")
        st.dataframe(data, use_container_width=True)
    else:
        st.warning(f"No data found for {selected_symbol} between {start_date} and {end_date}.")