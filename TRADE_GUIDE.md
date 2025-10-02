## ⚙️ Настройки в .env

Вы можете полностью настроить бота через файл `.env`:

| Параметр                      | Описание                                      | Примеры                     |
|-------------------------------|-----------------------------------------------|-----------------------------|
| `TIMEFRAME`                   | Таймфрейм (1, 5, 15, 60, 240, D)             | `1`, `5`, `15`              |
| `RSI_OVERSOLD_THRESHOLD`      | Порог перепроданности                         | `35`, `40`, `45`            |
| `RSI_OVERBOUGHT_THRESHOLD`    | Порог перекупленности                         | `65`, `60`, `55`            |
| `MIN_CONDITIONS_FOR_SIGNAL`   | Мин. условий для сигнала (2 или 3)            | `2`, `3`                    |
| `STOP_LOSS_PERCENT`           | Стоп-лосс в %                                 | `0.5`, `1.0`, `2.0`         |
| `TAKE_PROFIT_PERCENT`         | Тейк-профит в %                               | `0.5`, `1.0`, `2.0`         |
| `ALLOW_MULTIPLE_POSITIONS`    | Разрешить несколько открытых позиций          | `True`, `False`             |

---

## 🧪 Примеры настроек для разных стратегий

### 🚀 Скальпинг (много сделок)
```ini
TIMEFRAME=1
RSI_OVERSOLD_THRESHOLD=40
RSI_OVERBOUGHT_THRESHOLD=60
MIN_CONDITIONS_FOR_SIGNAL=2
STOP_LOSS_PERCENT=0.5
TAKE_PROFIT_PERCENT=0.5
ALLOW_MULTIPLE_POSITIONS=False

📈 Дневная торговля (меньше сделок, надежнее)
TIMEFRAME=15
RSI_OVERSOLD_THRESHOLD=35
RSI_OVERBOUGHT_THRESHOLD=65
MIN_CONDITIONS_FOR_SIGNAL=3
STOP_LOSS_PERCENT=1.0
TAKE_PROFIT_PERCENT=2.0
ALLOW_MULTIPLE_POSITIONS=False

🔄 Свинг-трейдинг (длинные позиции)
TIMEFRAME=60
RSI_OVERSOLD_THRESHOLD=30
RSI_OVERBOUGHT_THRESHOLD=70
MIN_CONDITIONS_FOR_SIGNAL=3
STOP_LOSS_PERCENT=2.0
TAKE_PROFIT_PERCENT=5.0
ALLOW_MULTIPLE_POSITIONS=False