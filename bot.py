import logging
import time
import os
from dotenv import load_dotenv
from bybit_client import BybitClient
from trading_strategy import TradingStrategy
from order_manager import OrderManager
from reporter import Reporter

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_bot.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def main():
    load_dotenv()

    api_key = os.getenv("BYBIT_API_KEY")
    api_secret = os.getenv("BYBIT_API_SECRET")
    symbol = os.getenv("SYMBOL", "BTCUSDT")
    timeframe = os.getenv("TIMEFRAME", "15")

    # Новые параметры из .env
    rsi_oversold_threshold = float(os.getenv("RSI_OVERSOLD_THRESHOLD", "35"))
    rsi_overbought_threshold = float(os.getenv("RSI_OVERBOUGHT_THRESHOLD", "65"))
    min_conditions_for_signal = int(os.getenv("MIN_CONDITIONS_FOR_SIGNAL", "3"))
    stop_loss_percent = float(os.getenv("STOP_LOSS_PERCENT", "1.0"))
    take_profit_percent = float(os.getenv("TAKE_PROFIT_PERCENT", "2.0"))
    allow_multiple_positions = os.getenv("ALLOW_MULTIPLE_POSITIONS", "False").lower() == "true"

    if not api_key or not api_secret:
        logging.critical("🛑 Не найдены API ключи в .env! Проверьте файл.")
        return

    logging.info(f"[KEY] Используется API Key: {api_key[:8]}...")
    logging.info(f"[PAIR] Торговая пара: {symbol}")
    logging.info(f"[TIMEFRAME] Таймфрейм: {timeframe}")
    logging.info(f"[STRATEGY] RSI Oversold: {rsi_oversold_threshold}, Overbought: {rsi_overbought_threshold}")
    logging.info(f"[STRATEGY] Мин. условий для сигнала: {min_conditions_for_signal}")
    logging.info(f"[RISK] Stop Loss: {stop_loss_percent}%, Take Profit: {take_profit_percent}%")
    logging.info(f"[POSITION] Разрешено несколько позиций: {allow_multiple_positions}")

    client = BybitClient(api_key, api_secret)
    strategy = TradingStrategy(client, rsi_oversold_threshold, rsi_overbought_threshold, min_conditions_for_signal)
    order_manager = OrderManager(client)
    reporter = Reporter()

    logging.info("[START] Бот запущен. Начинаю торговлю на паре %s, таймфрейм %s", symbol, timeframe)

    position_open = False
    entry_price = None
    position_size = 0.0
    stop_loss_price = None
    take_profit_price = None

    while True:
        try:
            logging.info("[CHECK] Проверка условий...")

            # Получаем данные
            klines = client.get_klines(symbol, interval=timeframe, limit=100)
            if len(klines) < 50:
                logging.warning(f"[DATA] Недостаточно данных для анализа на TF={timeframe}. Жду следующего цикла.")
                time.sleep(60)
                continue

            # Принятие решения
            decision = strategy.evaluate(symbol, klines, timeframe)

            if decision == "BUY":
                if not position_open or allow_multiple_positions:
                    logging.info(f"[BUY SIGNAL] Сигнал на покупку на TF={timeframe}!")
                    balance = client.get_balance()
                    if not balance:
                        logging.error("[BALANCE] Не удалось получить баланс. Пропускаем сделку.")
                        time.sleep(60)
                        continue

                    usdt_balance = float(balance['availableBalance'])
                    risk_amount = usdt_balance * 0.05  # 5% риска

                    # Рассчитываем объем
                    last_price = float(klines[-1][4])  # close price
                    qty = risk_amount / last_price

                    # Размещаем ордер
                    order = order_manager.place_market_order(symbol, "Buy", qty)
                    if order:
                        position_open = True
                        entry_price = last_price
                        position_size = qty
                        stop_loss_price = entry_price * (1 - stop_loss_percent / 100)  # -0.5%
                        take_profit_price = entry_price * (1 + take_profit_percent / 100)  # +0.5%

                        logging.info(f"[OPEN] Позиция открыта: {qty:.6f} BTC по цене {entry_price:.2f} на TF={timeframe}")
                        logging.info(f"[SL/TP] Stop Loss: {stop_loss_price:.2f} | Take Profit: {take_profit_price:.2f}")

            elif decision == "SELL" and position_open:
                logging.info(f"[SELL SIGNAL] Сигнал на продажу на TF={timeframe}!")
                order = order_manager.place_market_order(symbol, "Sell", position_size)
                if order:
                    exit_price = float(klines[-1][4])
                    pnl = (exit_price - entry_price) * position_size
                    pnl_percent = (pnl / (entry_price * position_size)) * 100

                    reporter.record_trade(
                        symbol=symbol,
                        direction="LONG",
                        entry_price=entry_price,
                        exit_price=exit_price,
                        volume=position_size,
                        pnl=pnl,
                        pnl_percent=pnl_percent,
                        reason="Signal",
                        timeframe=timeframe
                    )

                    position_open = False
                    entry_price = None
                    position_size = 0.0
                    stop_loss_price = None
                    take_profit_price = None

                    logging.info(f"[CLOSE] Позиция закрыта: PNL = {pnl:.2f} USDT ({pnl_percent:+.2f}%) на TF={timeframe}")

            # Проверяем сработали ли TP/SL (эмуляция)
            elif position_open:
                current_price = float(klines[-1][4])
                if current_price <= stop_loss_price:
                    logging.info(f"[STOP LOSS] Сработал стоп-лосс на TF={timeframe}!")
                    order = order_manager.place_market_order(symbol, "Sell", position_size)
                    if order:
                        exit_price = current_price
                        pnl = (exit_price - entry_price) * position_size
                        pnl_percent = (pnl / (entry_price * position_size)) * 100

                        reporter.record_trade(
                            symbol=symbol,
                            direction="LONG",
                            entry_price=entry_price,
                            exit_price=exit_price,
                            volume=position_size,
                            pnl=pnl,
                            pnl_percent=pnl_percent,
                            reason="Stop Loss",
                            timeframe=timeframe
                        )

                        position_open = False
                        entry_price = None
                        position_size = 0.0
                        stop_loss_price = None
                        take_profit_price = None

                elif current_price >= take_profit_price:
                    logging.info(f"[TAKE PROFIT] Сработал тейк-профит на TF={timeframe}!")
                    order = order_manager.place_market_order(symbol, "Sell", position_size)
                    if order:
                        exit_price = current_price
                        pnl = (exit_price - entry_price) * position_size
                        pnl_percent = (pnl / (entry_price * position_size)) * 100

                        reporter.record_trade(
                            symbol=symbol,
                            direction="LONG",
                            entry_price=entry_price,
                            exit_price=exit_price,
                            volume=position_size,
                            pnl=pnl,
                            pnl_percent=pnl_percent,
                            reason="Take Profit",
                            timeframe=timeframe
                        )

                        position_open = False
                        entry_price = None
                        position_size = 0.0
                        stop_loss_price = None
                        take_profit_price = None

            else:
                logging.info(f"[HOLD] Держать позицию на TF={timeframe}")

            time.sleep(60)  # Пауза 1 минута

        except Exception as e:
            logging.error(f"[MAIN LOOP ERROR] {str(e)} на TF={timeframe}")
            time.sleep(60)

if __name__ == "__main__":
    main()