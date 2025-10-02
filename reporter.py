import csv
import logging
from datetime import datetime
import os

class Reporter:
    def __init__(self):
        self.report_file = "trading_report.csv"
        # Создаем заголовки, если файл пустой
        if not self._file_exists():
            with open(self.report_file, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Open Time", "Close Time", "Symbol", "Direction",
                    "Entry Price", "Exit Price", "Volume", "PNL (USDT)",
                    "PNL (%)", "Reason", "Timeframe"
                ])
            logging.info("[REPORT] Создан отчетный файл: %s", self.report_file)

    def _file_exists(self):
        return os.path.exists(self.report_file)

    def record_trade(self, symbol, direction, entry_price, exit_price, volume, pnl, pnl_percent, reason, timeframe=None):
        """Записывает сделку в CSV"""
        try:
            open_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            close_time = open_time

            with open(self.report_file, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    open_time,
                    close_time,
                    symbol,
                    direction,
                    round(entry_price, 2),
                    round(exit_price, 2),
                    round(volume, 6),
                    round(pnl, 2),
                    round(pnl_percent, 2),
                    reason,
                    timeframe or "N/A"
                ])

            logging.info(f"[TRADE] Записана сделка: {symbol} | PNL: {pnl:.2f} USDT ({pnl_percent:+.2f}%) на TF={timeframe}")

        except Exception as e:
            logging.error(f"[REPORT ERROR] {str(e)}")