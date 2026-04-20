import ccxt
import pandas as pd
import ta
import asyncio
from telegram import Bot
from datetime import datetime
import pytz

TOKEN = "8523703200:AAEDAZj8zVabUZGJutH8Ayh_jHi9rgdolPs"
CHAT_ID = "6332884244"

SYMBOL = "BTC/USDT:USDT"
TIMEFRAME = "1h"

exchange = ccxt.bitget({
    "options": {
        "defaultType": "swap"
    }
})

bot = Bot(token=TOKEN)

last_signal = None

async def send_startup_message():
    wib = pytz.timezone("Asia/Jakarta")
    now = datetime.now(wib).strftime("%H:%M WIB")

    await bot.send_message(
        CHAT_ID,
        f"✅ BOT ONLINE\nBTCUSDT Futures H1\nStatus: Connected\nTime: {now}"
    )

async def check_market():
    global last_signal

    await send_startup_message()

    while True:
        try:
            ohlcv = exchange.fetch_ohlcv(SYMBOL, timeframe=TIMEFRAME, limit=100)

            df = pd.DataFrame(
                ohlcv,
                columns=["time","open","high","low","close","volume"]
            )

            stoch = ta.momentum.StochasticOscillator(
                high=df["high"],
                low=df["low"],
                close=df["close"],
                window=5,
                smooth_window=3
            )

            df["k"] = stoch.stoch()
            df["d"] = stoch.stoch_signal()

            # candle yang sudah close
            k_prev = df["k"].iloc[-3]
            k_now  = df["k"].iloc[-2]
            d_now  = df["d"].iloc[-2]
            price  = df["close"].iloc[-2]

            signal = None

            # CROSS DOWN 80 → SELL SIGNAL
            if k_prev > 80 and k_now < 80:
                signal = "OVERBOUGHT"

            # CROSS UP 20 → BUY SIGNAL
            elif k_prev < 20 and k_now > 20:
                signal = "OVERSOLD"

            if signal != last_signal and signal is not None:

                wib = pytz.timezone("Asia/Jakarta")
                now = datetime.now(wib).strftime("%H:%M WIB")

                message = f"""
🚨 BTCUSDT FUTURES | H1

Signal : {signal}
Close  : {price}
Stoch  : {k_now:.2f} / {d_now:.2f}
Time   : {now}
"""

                await bot.send_message(CHAT_ID, message)

            last_signal = signal

        except Exception as e:
            print("Runtime Error:", e)

        await asyncio.sleep(300)

asyncio.run(check_market())
