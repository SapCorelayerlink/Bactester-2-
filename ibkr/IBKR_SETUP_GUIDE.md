# 🔌 IBKR Gateway Setup Guide

This guide will help you set up IBKR Gateway for paper trading integration with the Bactester platform.

## 📋 Prerequisites

1. **Interactive Brokers Account**
   - Paper trading account (recommended for testing)
   - Live account (for production trading)

2. **IBKR Gateway Software**
   - Download from IBKR website
   - Compatible with Windows, macOS, and Linux

3. **Python Dependencies**
   ```bash
   pip install ib_insync
   ```

## 🚀 Step-by-Step Setup

### Step 1: Download and Install IBKR Gateway

1. **Download IBKR Gateway**
   - Go to [IBKR Downloads](https://www.interactivebrokers.com/en/trading/ib-api.php)
   - Download "IBKR Gateway" for your operating system
   - Install the software

2. **Launch IBKR Gateway**
   - Start the IBKR Gateway application
   - You'll see a login screen

### Step 2: Configure IBKR Gateway

1. **Login to Gateway**
   - Use your IBKR credentials
   - Select "Paper Trading" for testing
   - Click "Login"

2. **Enable API Connections**
   - In Gateway, go to **Edit** → **Global Configuration**
   - Navigate to **API** → **Settings**
   - Enable **Enable ActiveX and Socket Clients**
   - Set **Socket port** to **4002** (for paper trading)
   - Set **Read-Only API** to **No**
   - Click **OK**

3. **Configure Paper Trading**
   - Go to **Configure** → **Paper Trading**
   - Set initial balance (e.g., $100,000)
   - Enable **Enable Paper Trading**
   - Click **OK**

### Step 3: Test Connection

1. **Run the Test Script**
   ```bash
   python test_scripts/test_ibkr_integration.py
   ```

2. **Expected Output**
   ```
   🔌 TESTING IBKR INTEGRATION
   ============================================================
   📋 Prerequisites:
      1. IBKR Gateway should be running
      2. Paper trading account should be configured
      3. Gateway should be listening on port 4002
      4. API connections should be enabled

   🔧 Creating IBKR manager...
   ✅ IBKR manager created

   🔌 TEST 1: Basic Connection
   ----------------------------------------
   Connecting to IBKR Gateway...
   ✅ Connected successfully in 1.23 seconds
   ```

## 🔧 Configuration Options

### Connection Settings

```python
from brokers.ibkr_manager import IBKRManager

# Default settings (paper trading)
ibkr = IBKRManager(
    host="127.0.0.1",      # Localhost
    port=4002,             # Paper trading port
    client_id=1,           # Unique client ID
    timeout=20             # Connection timeout
)

# Live trading settings
ibkr_live = IBKRManager(
    host="127.0.0.1",
    port=4001,             # Live trading port
    client_id=2,
    timeout=20
)
```

### Port Configuration

| Trading Type | Port | Description |
|--------------|------|-------------|
| Paper Trading | 4002 | Safe for testing |
| Live Trading | 4001 | Real money trading |
| Paper Trading (Alt) | 4003 | Alternative paper port |

## 📊 Testing Features

### 1. Connection Test
```python
# Test basic connection
connected = await ibkr.connect()
print(f"Connected: {connected}")
```

### 2. Account Information
```python
# Get account details
account_info = await ibkr.get_account_info()
print(f"Cash Balance: ${account_info['cash_balance']:,.2f}")
print(f"Buying Power: ${account_info['buying_power']:,.2f}")
```

### 3. Market Data
```python
# Get historical data
df = await ibkr.get_historical_data(
    symbol="AAPL",
    timeframe="1 day",
    start_date="2024-01-01",
    end_date="2024-01-31"
)
```

### 4. Order Placement
```python
# Place a limit order
order_result = await ibkr.place_order({
    'symbol': 'AAPL',
    'qty': 10,
    'side': 'BUY',
    'order_type': 'LMT',
    'limit_price': 150.00
})
```

### 5. Position Management
```python
# Get current positions
positions = await ibkr.get_positions()
for pos in positions:
    print(f"{pos['symbol']}: {pos['position']} shares")
```

## 🛠️ Troubleshooting

### Common Issues

1. **Connection Failed**
   ```
   ❌ Failed to connect
   ```
   **Solutions:**
   - Ensure IBKR Gateway is running
   - Check if port 4002 is open
   - Verify API connections are enabled
   - Check firewall settings

2. **API Not Enabled**
   ```
   Error: API connections not enabled
   ```
   **Solution:**
   - Go to Gateway → Edit → Global Configuration → API → Settings
   - Enable "Enable ActiveX and Socket Clients"

3. **Wrong Port**
   ```
   Error: Connection refused
   ```
   **Solution:**
   - Verify you're using port 4002 for paper trading
   - Check Gateway configuration

4. **Authentication Failed**
   ```
   Error: Authentication failed
   ```
   **Solutions:**
   - Verify IBKR credentials
   - Check if account is active
   - Ensure paper trading is enabled

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Then run your tests
await ibkr.connect()
```

## 🔒 Security Considerations

1. **Paper Trading First**
   - Always test with paper trading before live trading
   - Paper trading uses port 4002
   - No real money is at risk

2. **API Security**
   - Keep your IBKR credentials secure
   - Don't share API access
   - Use read-only mode when possible

3. **Network Security**
   - Run Gateway on localhost (127.0.0.1)
   - Don't expose API ports to the internet
   - Use firewall to restrict access

## 📈 Integration with Strategies

### Using IBKR with Strategies

```python
from brokers.ibkr_manager import ibkr_manager
from strategies.Supertrend import IntradaySupertrendMA

# Create strategy with IBKR broker
strategy = IntradaySupertrendMA(
    name="IBKR_Supertrend",
    broker=ibkr_manager,
    params={
        'symbol': 'AAPL',
        'quantity': 100,
        'supertrend_length': 10,
        'supertrend_multiplier': 3.0
    }
)

# Run strategy
await strategy.run()
```

### Real-time Data Streaming

```python
def on_market_data(data):
    print(f"{data['symbol']}: ${data['price']:.2f}")

# Start streaming
await ibkr.stream_market_data('AAPL', on_market_data, 'trades')
```

## 🎯 Best Practices

1. **Start with Paper Trading**
   - Test all functionality with paper trading first
   - Verify order placement and execution
   - Test error handling

2. **Monitor Connection**
   - Check connection status regularly
   - Implement reconnection logic
   - Log all trading activities

3. **Risk Management**
   - Set position limits
   - Use stop-loss orders
   - Monitor account balance

4. **Testing**
   - Run comprehensive tests before live trading
   - Test during market hours for real data
   - Verify all order types work correctly

## 📞 Support

If you encounter issues:

1. **Check IBKR Documentation**
   - [IBKR API Documentation](https://interactivebrokers.github.io/tws-api/)
   - [Gateway User Guide](https://www.interactivebrokers.com/en/trading/ib-api.php)

2. **Verify Setup**
   - Run the test script: `python test_scripts/test_ibkr_integration.py`
   - Check Gateway logs for errors
   - Verify network connectivity

3. **Common Solutions**
   - Restart IBKR Gateway
   - Check firewall settings
   - Verify account permissions

## ✅ Success Checklist

- [ ] IBKR Gateway installed and running
- [ ] Paper trading account configured
- [ ] API connections enabled (port 4002)
- [ ] Test script runs successfully
- [ ] Can retrieve account information
- [ ] Can get market data
- [ ] Can place and cancel orders
- [ ] Connection is stable
- [ ] Error handling works correctly

Once all items are checked, your IBKR integration is ready for use! 🎉
