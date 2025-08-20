# 🔌 IBKR Gateway Setup Guide

Complete guide to set up Interactive Brokers Gateway for paper trading with the Bactester platform.

## 📋 Prerequisites

1. **Interactive Brokers Account**
   - Paper trading account (recommended for testing)
   - Account must be funded and active
   - API access enabled

2. **System Requirements**
   - Windows, macOS, or Linux
   - Java 8 or higher
   - Stable internet connection

## 🚀 Step 1: Download and Install IBKR Gateway

### Download
1. Go to [IBKR API Downloads](https://www.interactivebrokers.com/en/trading/ib-api.php)
2. Click on "IBKR Gateway" 
3. Download for your operating system:
   - Windows: `IBGateway-stable-standalone-windows-x64.exe`
   - macOS: `IBGateway-stable-standalone-macos-x64.dmg`
   - Linux: `IBGateway-stable-standalone-linux-x64.sh`

### Install
1. Run the installer
2. Follow installation wizard
3. Install to default location (recommended)

## 🔧 Step 2: Configure IBKR Gateway

### Launch Gateway
1. Start IBKR Gateway application
2. You'll see the login screen

### Login Configuration
1. **Username**: Your IBKR username
2. **Password**: Your IBKR password
3. **Trading Mode**: Select "Paper Trading" for testing
4. Click "Login"

### API Configuration
1. After login, go to **Edit** → **Global Configuration**
2. Navigate to **API** → **Settings**
3. Configure the following:
   - ✅ **Enable ActiveX and Socket Clients**
   - **Socket port**: `4002` (for paper trading)
   - **Master Client ID**: `0` (default)
   - ❌ **Read-Only API**: Set to "No"
   - ✅ **Download open orders on connection**
   - **Trusted IPs**: `127.0.0.1` (localhost)
4. Click **OK** to save

### Paper Trading Setup
1. Go to **Configure** → **Paper Trading Account**
2. Set **Starting Balance**: `$100,000` (or desired amount)
3. **Account Currency**: `USD`
4. **Enable Paper Trading**: ✅ Checked
5. Click **Apply**

## 🧪 Step 3: Test Connection

### Verify Gateway is Running
1. Gateway should show "Connected" status
2. You should see account information displayed
3. Port 4002 should be listening

### Test with Bactester
Run the basic test:
```bash
python ibkr/test_ibkr_simple.py
```

Expected output:
```
🔌 TESTING IBKR INTEGRATION - BASIC
==================================================
✅ IBKR Manager imported successfully
✅ IBKR Manager instance created successfully
✅ ib_insync is installed
```

Run the full integration test:
```bash
python ibkr/test_ibkr_integration.py
```

## 🔧 Port Configuration

| Trading Type | Port | Description |
|--------------|------|-------------|
| **Paper Trading** | `4002` | Safe for testing, virtual money |
| **Live Trading** | `4001` | Real money trading (use with caution) |

## 🛠️ Troubleshooting

### Common Issues

**1. Connection Refused**
```
Error: Connection refused on port 4002
```
**Solutions:**
- Ensure IBKR Gateway is running
- Check API settings are enabled
- Verify port 4002 is configured
- Check firewall settings

**2. Authentication Failed**
```
Error: Authentication failed
```
**Solutions:**
- Verify IBKR username/password
- Ensure account is active
- Check paper trading is enabled
- Try logging out and back in

**3. API Not Enabled**
```
Error: Socket clients not enabled
```
**Solutions:**
- Go to Gateway → Edit → Global Configuration → API
- Enable "ActiveX and Socket Clients"
- Restart Gateway

**4. Port Already in Use**
```
Error: Port 4002 already in use
```
**Solutions:**
- Close other applications using port 4002
- Change Gateway port to 4003
- Update Bactester configuration accordingly

### Debug Steps
1. **Check Gateway Status**: Should show "Connected"
2. **Verify API Settings**: API tab should show port 4002 enabled
3. **Test Port**: Use `telnet 127.0.0.1 4002` to test connectivity
4. **Check Logs**: Gateway logs show connection attempts

## 🔒 Security Considerations

1. **Paper Trading First**: Always test with paper trading before live
2. **Localhost Only**: Keep API access restricted to 127.0.0.1
3. **Firewall**: Don't expose IBKR ports to internet
4. **Credentials**: Keep login credentials secure

## 📈 Integration with Strategies

### Basic Usage
```python
from ibkr.ibkr_manager import IBKRManager
import asyncio

async def main():
    # Create IBKR manager
    ibkr = IBKRManager(
        host="127.0.0.1",
        port=4002,  # Paper trading
        client_id=1,
        timeout=20
    )
    
    # Connect
    await ibkr.connect()
    
    # Get account info
    account = await ibkr.get_account_info()
    print(f"Balance: ${account['cash_balance']}")
    
    # Disconnect
    await ibkr.disconnect()

# Run
asyncio.run(main())
```

### With Strategies
```python
from ibkr.ibkr_manager import IBKRManager
from strategies.Supertrend import IntradaySupertrendMA

async def run_strategy():
    # Setup IBKR
    ibkr = IBKRManager()
    await ibkr.connect()
    
    # Create strategy
    strategy = IntradaySupertrendMA(
        symbol='AAPL',
        quantity=100,
        broker=ibkr
    )
    
    # Run strategy
    await strategy.run()
```

## ✅ Verification Checklist

Before using with real strategies:

- [ ] IBKR Gateway installed and running
- [ ] Successfully logged into paper trading account
- [ ] API connections enabled (port 4002)
- [ ] Basic test passes: `python ibkr/test_ibkr_simple.py`
- [ ] Full integration test passes: `python ibkr/test_ibkr_integration.py`
- [ ] Can retrieve account information
- [ ] Can get market data
- [ ] Can place test orders
- [ ] Orders execute correctly
- [ ] No connection errors

## 📞 Support

If you encounter issues:

1. **Check IBKR Status**: [IBKR System Status](https://www.interactivebrokers.com/en/general/systemStatus.php)
2. **API Documentation**: [IBKR API Guide](https://interactivebrokers.github.io/tws-api/)
3. **Gateway Logs**: Check Gateway application logs for errors
4. **Test Scripts**: Run `python ibkr/test_ibkr_simple.py` for diagnostics

---

**🎉 Once setup is complete, your IBKR integration is ready for paper trading!**
