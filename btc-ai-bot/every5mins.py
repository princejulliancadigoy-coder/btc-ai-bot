import telebot
import requests
import time
import threading

# =========================
# TELEGRAM CONFIG
# =========================

BOT_TOKEN = "8933602846:AAFHVUCNm0v2xADW2rWRYnKG742mv2dbIYQ"
CHAT_ID = "5321475130"

bot = telebot.TeleBot(BOT_TOKEN)

# =========================
# GLOBAL VARIABLES
# =========================

latest_price = 0
latest_volume = 0

price_history = []

# =========================
# GET MARKET DATA
# =========================

def get_market_data():

    url = "https://api.bybit.com/v5/market/tickers?category=spot&symbol=BTCUSDT"

    response = requests.get(url)

    data = response.json()

    ticker = data["result"]["list"][0]

    price = float(ticker["lastPrice"])
    volume = float(ticker["volume24h"])

    return price, volume

# =========================
# MARKET MONITOR
# =========================

def market_monitor():

    global latest_price
    global latest_volume
    global price_history

    while True:

        try:

            price, volume = get_market_data()

            latest_price = price
            latest_volume = volume

            # save history
            price_history.append(price)

            # keep only 15 entries
            # 20 sec x 15 = 5 mins

            if len(price_history) > 15:
                price_history.pop(0)

            print(f"BTC Price: {price}")

            # =========================
            # AUTO 5 MIN ANALYSIS
            # =========================

            if len(price_history) >= 15:

                old_price = price_history[0]

                change_5m = price - old_price

                trend = "SIDEWAYS"
                signal = "No strong signal"

                if change_5m > 50:

                    trend = "📈 BULLISH"
                    signal = "Possible BUY momentum"

                elif change_5m < -50:

                    trend = "📉 BEARISH"
                    signal = "Possible SELL pressure"

                message = f"""
🚨 BTC/USDT 5M SIGNAL

Current Price:
{price}

5 Minute Change:
{change_5m:.2f}

24H Volume:
{volume:,.0f}

Trend:
{trend}

Signal:
{signal}
"""

                # AUTO SEND TO TELEGRAM
                bot.send_message(CHAT_ID, message)

                print("Signal sent to Telegram!")

                # wait 5 mins before next signal
                time.sleep(300)

            time.sleep(20)

        except Exception as e:

            print("Monitor Error:", e)

            time.sleep(10)

# =========================
# /price COMMAND
# =========================

@bot.message_handler(commands=['price'])
def price_command(message):

    text = f"""
💰 BTC/USDT PRICE

Current Price:
{latest_price}

24H Volume:
{latest_volume:,.0f}
"""

    bot.reply_to(message, text)

# =========================
# START THREAD
# =========================

threading.Thread(target=market_monitor).start()

# =========================
# START BOT
# =========================

print("Bot Running...")

bot.infinity_polling()
