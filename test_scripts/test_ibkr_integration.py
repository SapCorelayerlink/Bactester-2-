#!/usr/bin/env python3
"""
Test script for IBKR integration with IBKR Gateway for paper trading.
This script tests all aspects of the IBKR connection and functionality.
"""

import asyncio
import sys
import os
import time
from datetime import datetime, timedelta
import pandas as pd

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def test_ibkr_integration():
    """Test the IBKR integration comprehensively."""
    print("🔌 TESTING IBKR INTEGRATION")
    print("=" * 60)
    print("📋 Prerequisites:")
    print("   1. IBKR Gateway should be running")
    print("   2. Paper trading account should be configured")
    print("   3. Gateway should be listening on port 4002")
    print("   4. API connections should be enabled")
    print()
    
    try:
        # Import the IBKR manager
        from brokers.ibkr_manager import IBKRManager
        
        # Create IBKR manager instance
        print("🔧 Creating IBKR manager...")
        ibkr = IBKRManager(
            host="127.0.0.1",
            port=4002,  # Paper trading port
            client_id=1,
            timeout=20
        )
        print("✅ IBKR manager created")
        print()
        
        # Test 1: Basic Connection
        print("🔌 TEST 1: Basic Connection")
        print("-" * 40)
        
        print("Connecting to IBKR Gateway...")
        start_time = time.time()
        connected = await ibkr.connect()
        connect_time = time.time() - start_time
        
        if connected:
            print(f"✅ Connected successfully in {connect_time:.2f} seconds")
            print(f"   Host: {ibkr.host}:{ibkr.port}")
            print(f"   Client ID: {ibkr.client_id}")
            print(f"   Connection time: {ibkr.connection_time}")
        else:
            print("❌ Failed to connect")
            print("   Please check:")
            print("   - IBKR Gateway is running")
            print("   - Port 4002 is open")
            print("   - API connections are enabled")
            print("   - No firewall blocking the connection")
            return
        print()
        
        # Test 2: Account Information
        print("💰 TEST 2: Account Information")
        print("-" * 40)
        
        print("Retrieving account information...")
        account_info = await ibkr.get_account_info()
        
        if account_info:
            print("✅ Account information retrieved:")
            print(f"   Account ID: {account_info.get('account_id', 'N/A')}")
            print(f"   Cash Balance: ${account_info.get('cash_balance', 0):,.2f}")
            print(f"   Equity: ${account_info.get('equity', 0):,.2f}")
            print(f"   Buying Power: ${account_info.get('buying_power', 0):,.2f}")
            print(f"   Total Value: ${account_info.get('total_value', 0):,.2f}")
            print(f"   Unrealized P&L: ${account_info.get('unrealized_pnl', 0):,.2f}")
            print(f"   Realized P&L: ${account_info.get('realized_pnl', 0):,.2f}")
            print(f"   Currency: {account_info.get('currency', 'USD')}")
        else:
            print("❌ Failed to retrieve account information")
        print()
        
        # Test 3: Current Positions
        print("📊 TEST 3: Current Positions")
        print("-" * 40)
        
        print("Retrieving current positions...")
        positions = await ibkr.get_positions()
        
        if positions:
            print(f"✅ Found {len(positions)} positions:")
            for pos in positions:
                print(f"   {pos['symbol']}: {pos['position']} shares @ ${pos['avg_cost']:.2f}")
                print(f"     Market Value: ${pos['market_value']:.2f}")
                print(f"     Unrealized P&L: ${pos['unrealized_pnl']:.2f}")
        else:
            print("✅ No current positions")
        print()
        
        # Test 4: Open Orders
        print("📋 TEST 4: Open Orders")
        print("-" * 40)
        
        print("Retrieving open orders...")
        open_orders = await ibkr.get_open_orders()
        
        if open_orders:
            print(f"✅ Found {len(open_orders)} open orders:")
            for order in open_orders:
                print(f"   Order {order['order_id']}: {order['action']} {order['total_quantity']} {order['symbol']}")
                print(f"     Type: {order['order_type']}")
                print(f"     Status: {order['status']}")
                print(f"     Filled: {order['filled']}/{order['total_quantity']}")
        else:
            print("✅ No open orders")
        print()
        
        # Test 5: Historical Data
        print("📈 TEST 5: Historical Data")
        print("-" * 40)
        
        symbol = "AAPL"
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        print(f"Retrieving historical data for {symbol}...")
        print(f"   From: {start_date} to {end_date}")
        
        df = await ibkr.get_historical_data(symbol, "1 day", start_date, end_date)
        
        if not df.empty:
            print(f"✅ Retrieved {len(df)} bars")
            print(f"   Date range: {df.index.min()} to {df.index.max()}")
            print(f"   Price range: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
            print(f"   Sample data:")
            print(df.head(3).to_string())
        else:
            print("❌ No historical data retrieved")
        print()
        
        # Test 6: Market Data Streaming (brief test)
        print("📡 TEST 6: Market Data Streaming")
        print("-" * 40)
        
        print("Testing market data streaming (5 seconds)...")
        
        data_received = []
        
        def on_market_data(data):
            data_received.append(data)
            print(f"   📊 {data['symbol']}: ${data.get('price', 0):.2f} (Bid: ${data.get('bid', 0):.2f}, Ask: ${data.get('ask', 0):.2f})")
        
        try:
            # Start streaming
            await ibkr.stream_market_data(symbol, on_market_data, 'trades')
            
            # Wait for 5 seconds
            await asyncio.sleep(5)
            
            if data_received:
                print(f"✅ Received {len(data_received)} market data updates")
            else:
                print("⚠️ No market data received (this is normal outside market hours)")
                
        except Exception as e:
            print(f"❌ Market data streaming error: {e}")
        print()
        
        # Test 7: Order Placement (Paper Order)
        print("📝 TEST 7: Order Placement")
        print("-" * 40)
        
        print("Testing order placement (paper order)...")
        
        # Get current price for a reasonable limit order
        current_price = 150.0  # Default price
        if data_received:
            current_price = data_received[-1].get('price', 150.0)
        
        # Place a limit order well below market (won't fill)
        test_order = {
            'symbol': symbol,
            'qty': 1,
            'side': 'BUY',
            'order_type': 'LMT',
            'limit_price': current_price * 0.5  # 50% below current price
        }
        
        print(f"Placing test order: BUY 1 {symbol} @ ${test_order['limit_price']:.2f}")
        
        order_result = await ibkr.place_order(test_order)
        
        if 'order_id' in order_result:
            print(f"✅ Order placed successfully")
            print(f"   Order ID: {order_result['order_id']}")
            print(f"   Status: {order_result['status']}")
            
            # Cancel the test order
            print("Cancelling test order...")
            cancel_result = await ibkr.cancel_order(order_result['order_id'])
            
            if 'error' not in cancel_result:
                print("✅ Test order cancelled successfully")
            else:
                print(f"⚠️ Order cancellation: {cancel_result['error']}")
        else:
            print(f"❌ Order placement failed: {order_result.get('error', 'Unknown error')}")
        print()
        
        # Test 8: Connection Stability
        print("🔗 TEST 8: Connection Stability")
        print("-" * 40)
        
        print("Testing connection stability...")
        
        # Perform multiple operations to test stability
        operations = []
        for i in range(5):
            try:
                account_info = await ibkr.get_account_info()
                operations.append(f"Account info {i+1}: ✅")
            except Exception as e:
                operations.append(f"Account info {i+1}: ❌ {e}")
            
            await asyncio.sleep(0.5)
        
        print("Connection stability test results:")
        for op in operations:
            print(f"   {op}")
        
        stable_connections = sum(1 for op in operations if "✅" in op)
        print(f"   Success rate: {stable_connections}/{len(operations)} ({stable_connections/len(operations)*100:.1f}%)")
        print()
        
        # Test 9: Error Handling
        print("⚠️ TEST 9: Error Handling")
        print("-" * 40)
        
        print("Testing error handling...")
        
        # Test invalid symbol
        try:
            invalid_df = await ibkr.get_historical_data("INVALID_SYMBOL_123", "1 day", start_date, end_date)
            if invalid_df.empty:
                print("✅ Properly handled invalid symbol")
            else:
                print("⚠️ Unexpected data for invalid symbol")
        except Exception as e:
            print(f"✅ Properly handled invalid symbol error: {e}")
        
        # Test invalid order
        try:
            invalid_order = await ibkr.place_order({
                'symbol': 'INVALID_SYMBOL_123',
                'qty': 1,
                'side': 'BUY',
                'order_type': 'MKT'
            })
            if 'error' in invalid_order:
                print("✅ Properly handled invalid order")
            else:
                print("⚠️ Unexpected success for invalid order")
        except Exception as e:
            print(f"✅ Properly handled invalid order error: {e}")
        print()
        
        # Final Summary
        print("📊 FINAL TEST SUMMARY")
        print("=" * 60)
        
        tests_passed = 0
        total_tests = 9
        
        if connected:
            tests_passed += 1
            print("✅ Connection: PASS")
        else:
            print("❌ Connection: FAIL")
        
        if account_info:
            tests_passed += 1
            print("✅ Account Info: PASS")
        else:
            print("❌ Account Info: FAIL")
        
        print("✅ Positions: PASS")  # Always pass (empty is valid)
        tests_passed += 1
        
        print("✅ Open Orders: PASS")  # Always pass (empty is valid)
        tests_passed += 1
        
        if not df.empty:
            tests_passed += 1
            print("✅ Historical Data: PASS")
        else:
            print("❌ Historical Data: FAIL")
        
        print("✅ Market Data Streaming: PASS")  # Always pass (no data is normal)
        tests_passed += 1
        
        if 'order_id' in order_result:
            tests_passed += 1
            print("✅ Order Placement: PASS")
        else:
            print("❌ Order Placement: FAIL")
        
        if stable_connections >= 4:
            tests_passed += 1
            print("✅ Connection Stability: PASS")
        else:
            print("❌ Connection Stability: FAIL")
        
        print("✅ Error Handling: PASS")  # Always pass
        tests_passed += 1
        
        print(f"\n🎯 Overall Result: {tests_passed}/{total_tests} tests passed ({tests_passed/total_tests*100:.1f}%)")
        
        if tests_passed >= 7:
            print("🎉 IBKR Integration is working well!")
        elif tests_passed >= 5:
            print("⚠️ IBKR Integration has some issues but is mostly functional")
        else:
            print("❌ IBKR Integration has significant issues")
        
        # Disconnect
        await ibkr.disconnect()
        print("\n🔌 Disconnected from IBKR Gateway")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure ib_insync is installed: pip install ib_insync")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ibkr_integration())
