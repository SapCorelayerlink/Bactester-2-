# 🔌 IBKR Integration Module

This folder contains all IBKR (Interactive Brokers) related files for the Bactester platform.

## 📁 File Structure

```
ibkr/
├── README.md                    # This file - IBKR module documentation
├── ibkr_manager.py             # Main IBKR manager for paper trading
├── test_ibkr_integration.py    # Full integration test suite
├── test_ibkr_simple.py         # Basic functionality test
└── IBKR_SETUP_GUIDE.md         # Complete setup and configuration guide
```

## 🎯 Purpose

The IBKR integration module provides a complete interface to Interactive Brokers for:
- **Paper Trading** - Safe testing with virtual money
- **Real-time Market Data** - Live price feeds and streaming data
- **Order Management** - Place, modify, and cancel orders
- **Position Tracking** - Monitor current positions and P&L
- **Account Management** - Access account information and balances
- **Historical Data** - Retrieve historical price data

## 🚀 Quick Start

### 1. Basic Test (No IBKR Gateway Required)
```bash
python ibkr/test_ibkr_simple.py
```

### 2. Full Integration Test (Requires IBKR Gateway)
```bash
python ibkr/test_ibkr_integration.py
```

### 3. Setup IBKR Gateway
Follow the complete setup guide: `IBKR_SETUP_GUIDE.md`

## 🔧 Core Components

### IBKRManager (`ibkr_manager.py`)
The main class that handles all IBKR interactions:

```python
from ibkr.ibkr_manager import IBKRManager

# Create manager instance
ibkr = IBKRManager(
    host="127.0.0.1",
    port=4002,  # Paper trading port
    client_id=1,
    timeout=20
)

# Connect to IBKR Gateway
await ibkr.connect()

# Get account information
account_info = await ibkr.get_account_info()

# Place an order
order_result = await ibkr.place_order({
    'symbol': 'AAPL',
    'qty': 100,
    'side': 'BUY',
    'order_type': 'MKT'
})
```

## 📊 Features

### ✅ Implemented Features
- **Connection Management** - Connect/disconnect to IBKR Gateway
- **Account Information** - Get balances, equity, buying power
- **Position Management** - View current positions and P&L
- **Order Management** - Place, modify, cancel orders
- **Market Data** - Real-time quotes and historical data
- **Error Handling** - Comprehensive error management
- **Paper Trading** - Safe testing environment

### 🔒 Safety Features
- **Paper Trading First** - All operations use virtual money
- **Connection Monitoring** - Real-time connection status
- **Order Validation** - Safety checks for all orders
- **Error Recovery** - Automatic reconnection and retry logic

## 🧪 Testing

### Test Scripts
1. **`test_ibkr_simple.py`** - Basic functionality test
   - Tests imports and class creation
   - Validates method signatures
   - Checks dependencies
   - No IBKR Gateway required

2. **`test_ibkr_integration.py`** - Full integration test
   - Tests actual connection to IBKR Gateway
   - Validates all features end-to-end
   - Requires IBKR Gateway to be running
   - Tests paper trading functionality

### Running Tests
```bash
# Basic test (no gateway required)
python ibkr/test_ibkr_simple.py

# Full integration test (gateway required)
python ibkr/test_ibkr_integration.py
```

## 📚 Documentation

### Setup Guide (`IBKR_SETUP_GUIDE.md`)
Complete step-by-step instructions for:
- Installing IBKR Gateway
- Configuring API connections
- Setting up paper trading
- Troubleshooting common issues
- Security best practices

## 🔗 Integration with Strategies

The IBKR manager can be integrated with any Bactester strategy:

```python
from ibkr.ibkr_manager import IBKRManager
from strategies.YourStrategy import YourStrategy

# Initialize IBKR manager
ibkr = IBKRManager()

# Initialize strategy
strategy = YourStrategy()

# Connect to IBKR
await ibkr.connect()

# Run strategy with real market data
for bar in await ibkr.get_historical_data('AAPL', '1 day', '2024-01-01', '2024-01-31'):
    signal = strategy.on_bar(bar)
    
    if signal == 'BUY':
        await ibkr.place_order({
            'symbol': 'AAPL',
            'qty': 100,
            'side': 'BUY',
            'order_type': 'MKT'
        })
```

## ⚠️ Important Notes

### Port Configuration
- **Paper Trading**: Port 4002 (default)
- **Live Trading**: Port 4001 (use with caution)

### Security
- Always test with paper trading first
- Never share API credentials
- Use strong passwords for IBKR Gateway
- Monitor all trading activity

### Dependencies
- `ib_insync` - IBKR Python API wrapper
- `pandas` - Data manipulation
- `asyncio` - Asynchronous operations

## 🎯 Next Steps

1. **Read the Setup Guide** - `IBKR_SETUP_GUIDE.md`
2. **Install IBKR Gateway** - Follow setup instructions
3. **Run Basic Test** - `python ibkr/test_ibkr_simple.py`
4. **Configure Paper Trading** - Set up virtual account
5. **Test Integration** - `python ibkr/test_ibkr_integration.py`
6. **Deploy with Strategies** - Use with real market data

---

**🚀 Ready for production use with paper trading!**
