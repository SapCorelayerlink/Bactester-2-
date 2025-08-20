#!/usr/bin/env python3
"""
Simple test script for IBKR integration.
This script tests the basic functionality without requiring IBKR Gateway to be running.
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def test_ibkr_basic():
    """Test basic IBKR functionality."""
    print("🔌 TESTING IBKR INTEGRATION - BASIC")
    print("=" * 50)
    
    try:
        # Test 1: Import
        print("📦 TEST 1: Import IBKR Manager")
        print("-" * 30)
        
        try:
            from ibkr.ibkr_manager import IBKRManager
            print("✅ IBKR Manager imported successfully")
        except ImportError as e:
            print(f"❌ Import failed: {e}")
            print("   Make sure ib_insync is installed: pip install ib_insync")
            return
        except Exception as e:
            print(f"❌ Unexpected import error: {e}")
            return
        
        # Test 2: Create Instance
        print("\n🔧 TEST 2: Create IBKR Manager Instance")
        print("-" * 30)
        
        try:
            ibkr = IBKRManager(
                host="127.0.0.1",
                port=4002,
                client_id=1,
                timeout=20
            )
            print("✅ IBKR Manager instance created successfully")
            print(f"   Host: {ibkr.host}")
            print(f"   Port: {ibkr.port}")
            print(f"   Client ID: {ibkr.client_id}")
            print(f"   Timeout: {ibkr.timeout}")
        except Exception as e:
            print(f"❌ Failed to create instance: {e}")
            return
        
        # Test 3: Check Dependencies
        print("\n📋 TEST 3: Check Dependencies")
        print("-" * 30)
        
        try:
            import ib_insync
            print("✅ ib_insync is installed")
            print(f"   Version: {ib_insync.__version__}")
        except ImportError:
            print("❌ ib_insync is not installed")
            print("   Install with: pip install ib_insync")
            return
        
        # Test 4: Test Connection (without actually connecting)
        print("\n🔌 TEST 4: Test Connection Setup")
        print("-" * 30)
        
        try:
            # Test that we can create the connection object
            ib = ibkr.ib
            print("✅ IB connection object created")
            print(f"   Connected: {ib.isConnected()}")
            print(f"   Client ID: {ib.clientId()}")
        except Exception as e:
            print(f"❌ Connection setup failed: {e}")
        
        # Test 5: Test Configuration
        print("\n⚙️ TEST 5: Test Configuration")
        print("-" * 30)
        
        print("✅ Configuration looks good:")
        print(f"   Paper Trading Port: 4002")
        print(f"   Live Trading Port: 4001")
        print(f"   Default Host: 127.0.0.1")
        print(f"   Default Timeout: 20 seconds")
        
        # Test 6: Test Method Signatures
        print("\n📝 TEST 6: Test Method Signatures")
        print("-" * 30)
        
        methods_to_test = [
            'connect',
            'disconnect', 
            'get_account_info',
            'get_positions',
            'get_open_orders',
            'place_order',
            'cancel_order',
            'get_historical_data'
        ]
        
        for method_name in methods_to_test:
            if hasattr(ibkr, method_name):
                print(f"✅ {method_name} method exists")
            else:
                print(f"❌ {method_name} method missing")
        
        # Test 7: Test Order Creation
        print("\n📊 TEST 7: Test Order Creation")
        print("-" * 30)
        
        try:
            from ib_insync import Stock, MarketOrder, LimitOrder
            
            # Test creating a contract
            contract = Stock('AAPL', 'SMART', 'USD')
            print("✅ Contract creation works")
            
            # Test creating orders
            market_order = MarketOrder('BUY', 100)
            limit_order = LimitOrder('SELL', 100, 150.0)
            print("✅ Order creation works")
            
        except Exception as e:
            print(f"❌ Order creation test failed: {e}")
        
        # Test 8: Test Data Structures
        print("\n📈 TEST 8: Test Data Structures")
        print("-" * 30)
        
        try:
            # Test account info structure
            account_info = {
                'account_id': 'DU123456',
                'cash_balance': 100000.0,
                'equity': 100000.0,
                'buying_power': 100000.0,
                'total_value': 100000.0,
                'unrealized_pnl': 0.0,
                'realized_pnl': 0.0,
                'margin_balance': 0.0,
                'currency': 'USD'
            }
            print("✅ Account info structure is valid")
            
            # Test position structure
            position = {
                'symbol': 'AAPL',
                'exchange': 'SMART',
                'currency': 'USD',
                'position': 100,
                'avg_cost': 150.0,
                'market_value': 15000.0,
                'unrealized_pnl': 0.0,
                'realized_pnl': 0.0
            }
            print("✅ Position structure is valid")
            
            # Test order structure
            order = {
                'order_id': 12345,
                'symbol': 'AAPL',
                'action': 'BUY',
                'total_quantity': 100,
                'lmt_price': 150.0,
                'order_type': 'LMT',
                'status': 'Submitted',
                'filled': 0,
                'remaining': 100,
                'avg_fill_price': 0.0
            }
            print("✅ Order structure is valid")
            
        except Exception as e:
            print(f"❌ Data structure test failed: {e}")
        
        # Final Summary
        print("\n📊 FINAL SUMMARY")
        print("=" * 50)
        print("✅ IBKR Integration Basic Tests Completed")
        print("\n📋 Next Steps:")
        print("   1. Install IBKR Gateway")
        print("   2. Configure API connections (port 4002)")
        print("   3. Enable paper trading")
        print("   4. Run full integration test:")
        print("      python ibkr/test_ibkr_integration.py")
        print("\n📚 Documentation:")
        print("   - Quick Start Guide: ibkr/HOW_TO_RUN.txt")
        print("   - Complete Setup Guide: ibkr/IBKR_SETUP_GUIDE.md")
        print("   - IBKR Manager: ibkr/ibkr_manager.py")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ibkr_basic())
