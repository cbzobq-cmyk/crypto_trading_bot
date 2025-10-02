import logging
from pybit.unified_trading import HTTP
from dotenv import load_dotenv
import os

class BybitClient:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret

        if not self.api_key or not self.api_secret:
            raise ValueError("❌ API ключи не предоставлены!")

        self.client = HTTP(
            testnet=True,
            api_key=self.api_key,
            api_secret=self.api_secret,
            recv_window=5000
        )
        logging.info("[CONNECTED] Подключено к Bybit Testnet")

    def get_balance(self):
        try:
            response = self.client.get_wallet_balance(accountType="SPOT")
            if response['retCode'] != 0:
                raise Exception(f"API Error: {response['retMsg']}")

            for coin in response['result']['list'][0]['coin']:
                if coin['coin'] == 'USDT':
                    return {
                        'availableBalance': coin['availableToWithdraw'],
                        'totalBalance': coin['walletBalance']
                    }
            raise ValueError("USDT не найден в балансе")
        except Exception as e:
            logging.error("[BALANCE ERROR] %s", str(e))
            return None

    def get_klines(self, symbol, interval="15", limit=100):
        try:
            logging.info(f"[KLINE] Запрос свечей: {symbol} | TF={interval} | Limit={limit}")
            response = self.client.get_kline(
                category="spot",
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            if response['retCode'] != 0:
                raise Exception(f"API Error: {response['retMsg']}")
            klines = response['result']['list']
            klines.sort(key=lambda x: int(x[0]))
            return klines
        except Exception as e:
            logging.error(f"[KLINE ERROR] {str(e)} на таймфрейме {interval}")
            return []