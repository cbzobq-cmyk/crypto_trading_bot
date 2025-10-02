import logging

class OrderManager:
    def __init__(self, client):
        self.client = client

    def place_market_order(self, symbol, side, qty):
        """Размещает рыночный ордер"""
        return self.client.place_order(symbol, side, qty, "Market")