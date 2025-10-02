import pandas as pd
import ta
import logging

class TradingStrategy:
    def __init__(self, client, rsi_oversold_threshold=35, rsi_overbought_threshold=65, min_conditions_for_signal=3):
        self.client = client
        self.rsi_oversold_threshold = rsi_oversold_threshold
        self.rsi_overbought_threshold = rsi_overbought_threshold
        self.min_conditions_for_signal = min_conditions_for_signal

    def evaluate(self, symbol, klines, timeframe):
        """
        Оценивает условия для принятия решения: BUY, SELL, HOLD
        """
        try:
            # Преобразуем свечи в DataFrame
            df = pd.DataFrame(klines, columns=["open_time", "open", "high", "low", "close", "volume", "close_time"])
            df['close'] = pd.to_numeric(df['close'])
            df['open'] = pd.to_numeric(df['open'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])

            # Рассчитываем индикаторы
            df['rsi'] = ta.momentum.RSIIndicator(close=df['close'], window=14).rsi()
            macd = ta.trend.MACD(close=df['close'], window_fast=12, window_slow=26, window_sign=9)
            df['macd'] = macd.macd()
            df['macd_signal'] = macd.macd_signal()
            df['macd_hist'] = macd.macd_diff()
            df['ema_fast'] = ta.trend.EMAIndicator(close=df['close'], window=12).ema_indicator()
            df['ema_slow'] = ta.trend.EMAIndicator(close=df['close'], window=26).ema_indicator()

            # Проверяем пересечение EMA
            df['ema_cross_up'] = (df['ema_fast'].shift(1) < df['ema_slow'].shift(1)) & (df['ema_fast'] > df['ema_slow'])
            df['ema_cross_down'] = (df['ema_fast'].shift(1) > df['ema_slow'].shift(1)) & (df['ema_fast'] < df['ema_slow'])

            latest = df.iloc[-1]

            # Логика ИИ-решения
            rsi_oversold = latest['rsi'] < self.rsi_oversold_threshold
            rsi_overbought = latest['rsi'] > self.rsi_overbought_threshold
            ema_cross_up = latest['ema_cross_up']
            ema_cross_down = latest['ema_cross_down']
            macd_above_signal = latest['macd_hist'] > 0
            macd_below_signal = latest['macd_hist'] < 0

            # Сигнал на покупку: минимум self.min_conditions_for_signal условий
            buy_conditions = [rsi_oversold, ema_cross_up, macd_above_signal]
            buy_count = sum(buy_conditions)
            if buy_count >= self.min_conditions_for_signal:
                logging.info(f"[SIGNAL] BUY на TF={timeframe} (RSI={latest['rsi']:.1f}, Conditions={buy_count}/{self.min_conditions_for_signal})")
                return "BUY"

            # Сигнал на продажу: минимум self.min_conditions_for_signal условий
            sell_conditions = [rsi_overbought, ema_cross_down, macd_below_signal]
            sell_count = sum(sell_conditions)
            if sell_count >= self.min_conditions_for_signal:
                logging.info(f"[SIGNAL] SELL на TF={timeframe} (RSI={latest['rsi']:.1f}, Conditions={sell_count}/{self.min_conditions_for_signal})")
                return "SELL"

            else:
                logging.info(f"[HOLD] Нет сигналов на TF={timeframe} (RSI={latest['rsi']:.1f})")
                return "HOLD"

        except Exception as e:
            logging.error(f"[STRATEGY ERROR] {str(e)} на TF={timeframe}")
            return "HOLD"