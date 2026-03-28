import requests
import time
import datetime

# 🔐 YOUR DETAILS
token = "8299054383:AAEOmH2LWkYWrkJcTGrcthxfLo7HT4cOC1w"
chat_id = "7620866667"
api_key = "5e6444c5d0ab4923bcf5e27bba6bc699"

# 📊 SETTINGS
pairs = ["EUR/USD", "GBP/USD", "USD/JPY"]

price_data = {pair: [] for pair in pairs}
last_signal = {}

# 🔵 GET REAL MARKET PRICE (CANDLE DATA)
def get_price(pair):
    url = f"https://api.twelvedata.com/time_series?symbol={pair}&interval=1min&outputsize=1&apikey={api_key}"
    
    response = requests.get(url)
    data = response.json()
    
    try:
        price = float(data["values"][0]["close"])
        print(f"{pair} PRICE:", price)
        return price
    except:
        print(f"{pair} API error:", data)
        return None

# 🟣 RSI CALCULATION
def calculate_rsi(prices, period=6):
    if len(prices) < period + 1:
        return None
    
    gains = []
    losses = []
    
    for i in range(1, period + 1):
        change = prices[-i] - prices[-i-1]
        
        if change > 0:
            gains.append(change)
        else:
            losses.append(abs(change))
    
    avg_gain = sum(gains) / period if gains else 0
    avg_loss = sum(losses) / period if losses else 0
    
    if avg_loss == 0:
        return 100
    
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# 🟢 BALANCED PRO+ STRATEGY
def get_signal(pair, price):
    prices = price_data[pair]
    
    prices.append(price)
    
    if len(prices) > 10:
        prices.pop(0)
    
    if len(prices) < 10:
        return None
    
    print(f"{pair} HISTORY:", prices)
    
    # TREND (faster reaction)
    trend_up = prices[-1] > prices[-3]
    trend_down = prices[-1] < prices[-3]
    
    # MOMENTUM (relaxed)
    change = prices[-1] - prices[-2]
    
    # RSI
    rsi = calculate_rsi(prices)
    print(f"{pair} RSI:", rsi)
    
    if rsi is None:
        return None
    
    print(f"{pair} CHECK → TrendUp:{trend_up}, TrendDown:{trend_down}, Change:{change}, RSI:{rsi}")
    
    # 🔥 BALANCED CONDITIONS
    
    if trend_up and change > 0.00003 and rsi < 70:
        return "BUY"
    
    if trend_down and change < -0.00003 and rsi > 30:
        return "SELL"
    
    return None

# 🟡 ENTRY TIME
def get_entry_time():
    now = datetime.datetime.now()
    next_minute = (now + datetime.timedelta(minutes=1)).replace(second=0, microsecond=0)
    return next_minute.strftime("%H:%M:%S")

# 🔴 SEND SIGNAL TO TELEGRAM
def send_signal(pair, price, signal):
    if pair in last_signal and last_signal[pair] == signal:
        print(f"{pair} duplicate skipped")
        return
    
    last_signal[pair] = signal
    
    entry_time = get_entry_time()
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    
    message = f"""
📊 {pair} PRO+ SIGNAL

Action: {signal} {'⬆️' if signal == 'BUY' else '⬇️'}
Entry: {price:.5f}
Execute At: {entry_time}
Duration: 1 Minute
Time: {current_time}
"""
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    requests.post(url, data={
        "chat_id": chat_id,
        "text": message
    })
    
    print(f"{pair} SIGNAL SENT")

# 🔁 MAIN LOOP
while True:
    print("Bot running...\n")
    
    for pair in pairs:
        price = get_price(pair)
        
        if price:
            signal = get_signal(pair, price)
            
            if signal:
                send_signal(pair, price, signal)
    
    time.sleep(60)
