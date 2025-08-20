#!/usr/bin/env python3
"""
Test script to run a strategy with simulated live data.
This creates realistic market data and feeds it to the strategy.
"""

import asyncio
import sys
import os
import time
import random
import argparse
from datetime import datetime, timedelta
import pandas as pd

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class LiveDataSimulator:
    """Simulates live market data for strategy testing."""
    
    def __init__(self, symbol: str = "AAPL", base_price: float = 150.0):
        self.symbol = symbol
        self.base_price = base_price
        self.current_price = base_price
        self.volatility = 0.02  # 2% volatility
        self.trend = 0.0  # Slight upward trend
        self.time = datetime.now()
        
    def generate_bar(self) -> pd.Series:
        """Generate a realistic market bar."""
        # Add some randomness and trend
        price_change = random.gauss(self.trend, self.volatility)
        self.current_price *= (1 + price_change)
        
        # Ensure price doesn't go negative
        self.current_price = max(self.current_price, 1.0)
        
        # Generate OHLC from current price
        high = self.current_price * (1 + abs(random.gauss(0, 0.005)))
        low = self.current_price * (1 - abs(random.gauss(0, 0.005)))
        open_price = self.current_price * (1 + random.gauss(0, 0.002))
        close_price = self.current_price
        
        # Ensure OHLC relationship
        high = max(high, open_price, close_price)
        low = min(low, open_price, close_price)
        
        # Generate volume
        volume = int(random.gauss(1000000, 200000))
        volume = max(volume, 100000)
        
        # Update time
        self.time += timedelta(minutes=1)
        
        return pd.Series({
            'open': open_price,
            'high': high,
            'low': low,
            'close': close_price,
            'volume': volume,
            'timestamp': self.time
        })

async def test_strategy_live_simulation(strategy_name: str, duration_minutes: int = 10, verbose: bool = False):
    """Test a strategy with simulated live data."""
    print(f"\n{'='*80}")
    print(f"🎯 LIVE SIMULATION TEST: {strategy_name}")
    print(f"{'='*80}")
    
    start_time = time.time()
    
    try:
        # Import all strategies first
        strategy_modules = [
            "strategies.Turtle",
            "strategies.Bollinger_5EMA", 
            "strategies.rsi_vwap_strategy",
            "strategies.Pivot",
            "strategies.Supertrend",
            "strategies.Support_Resiatance",
            "strategies.SwingFailure",
            "strategies.enhanced_fibonacci_strategy",
            "strategies.Fibonnaci"
        ]
        
        for module_name in strategy_modules:
            try:
                __import__(module_name)
            except Exception as e:
                if verbose:
                    print(f"  ⚠️ Warning importing {module_name}: {e}")
        
        # Import necessary modules
        from core.registry import StrategyRegistry
        from brokers.paper_broker import PaperBroker
        
        # Check if strategy is registered
        if strategy_name not in StrategyRegistry.list():
            print(f"❌ Strategy '{strategy_name}' is NOT registered")
            print(f"Available strategies: {StrategyRegistry.list()}")
            return False
        
        print(f"✅ Strategy '{strategy_name}' found and registered")
        
        # Get strategy class
        strategy_class = StrategyRegistry.get(strategy_name)
        
        # Create broker
        broker = PaperBroker("live_test_broker", {'starting_cash': 10000})
        await broker.connect()
        print(f"✅ Paper broker created and connected")
        
        # Create strategy instance with appropriate parameters
        strategy_params = {
            'symbol': 'AAPL',
            'timeframe': '1d',
            'quantity': 100,
            'initial_capital': 10000
        }
        
        # Add strategy-specific parameters
        if strategy_name == "IntradaySupertrendMA":
            strategy_params.update({
                'base_timeframe': '1min',
                'ma_timeframe': '30min',
                'supertrend_timeframe': '3h',
                'supertrend_length': 10,
                'supertrend_multiplier': 3.0,
                'ma_type': 'SMA',
                'ma5_period': 5,
                'ma9_period': 9,
                'ma20_period': 20,
                'ma50_period': 50
            })
        elif strategy_name == "RSIVWAPStrategy":
            strategy_params.update({
                'rsi_period': 14,
                'rsi_overbought': 70,
                'rsi_oversold': 30,
                'vwap_period': 20
            })
        elif strategy_name == "BB5EMAStrategy":
            strategy_params.update({
                'bb_period': 20,
                'bb_std': 2,
                'ema_period': 5
            })
        elif strategy_name == "TurtleStrategy":
            strategy_params.update({
                'entry_period': 20,
                'exit_period': 10,
                'atr_period': 20
            })
        elif strategy_name == "SwingFailureStrategy":
            strategy_params.update({
                'swing_period': 10,
                'failure_threshold': 0.02
            })
        
        strategy = strategy_class(
            name=f"live_test_{strategy_name}",
            broker=broker,
            params=strategy_params
        )
        print(f"✅ Strategy instance created")
        
        # Initialize strategy
        await strategy.init()
        print(f"✅ Strategy initialized")
        
        # Create data simulator
        simulator = LiveDataSimulator(symbol='AAPL', base_price=150.0)
        
        print(f"🚀 Starting live simulation for {duration_minutes} minutes...")
        print(f"📊 Simulating 1-minute bars...")
        print()
        
        if verbose:
            print(f"{'Time':<12} {'Open':<8} {'High':<8} {'Low':<8} {'Close':<8} {'Volume':<10} {'Position':<10}")
            print("-" * 80)
        
        bar_count = 0
        trade_count = 0
        initial_equity = strategy.current_equity
        
        # Run simulation
        end_time = time.time() + (duration_minutes * 60)
        
        while time.time() < end_time:
            # Generate bar
            bar = simulator.generate_bar()
            bar_count += 1
            
            # Feed to strategy
            try:
                await strategy.on_bar(bar)
            except Exception as e:
                print(f"❌ Error processing bar: {e}")
                continue
            
            # Check for trades
            current_trades = len(getattr(strategy, 'trades', []))
            if current_trades > trade_count:
                trade_count = current_trades
                if verbose:
                    print(f"🎯 NEW TRADE DETECTED! Total trades: {trade_count}")
            
            # Print bar info
            if verbose and bar_count % 5 == 0:  # Print every 5th bar
                position = getattr(strategy, 'position', 0)
                position_str = {0: 'None', 1: 'Long', -1: 'Short'}.get(position, 'Unknown')
                
                print(f"{bar['timestamp'].strftime('%H:%M:%S'):<12} "
                      f"${bar['open']:<7.2f} ${bar['high']:<7.2f} ${bar['low']:<7.2f} "
                      f"${bar['close']:<7.2f} {bar['volume']:<10,} {position_str:<10}")
            
            # Sleep to simulate real-time
            await asyncio.sleep(0.1)  # 100ms between bars
        
        # Print final results
        final_equity = strategy.current_equity
        pnl = final_equity - initial_equity
        
        print(f"\n📊 SIMULATION RESULTS:")
        print(f"{'='*50}")
        print(f"⏱️ Duration: {duration_minutes} minutes")
        print(f"📈 Bars processed: {bar_count}")
        print(f"💰 Initial equity: ${initial_equity:.2f}")
        print(f"💰 Final equity: ${final_equity:.2f}")
        print(f"📊 P&L: ${pnl:.2f}")
        if initial_equity > 0:
            print(f"📊 Return: {(pnl/initial_equity)*100:.2f}%")
        else:
            print(f"📊 Return: N/A (initial equity was 0)")
        print(f"🎯 Total trades: {trade_count}")
        
        if hasattr(strategy, 'position'):
            position = strategy.position
            position_str = {0: 'No Position', 1: 'Long', -1: 'Short'}.get(position, 'Unknown')
            print(f"📍 Final position: {position_str}")
        
        # Calculate win rate if trades exist
        if hasattr(strategy, 'trades') and strategy.trades:
            winning_trades = sum(1 for trade in strategy.trades if trade.get('pnl', 0) > 0)
            win_rate = (winning_trades / len(strategy.trades)) * 100
            print(f"🏆 Win rate: {win_rate:.1f}%")
        
        execution_time = time.time() - start_time
        print(f"⏱️ Total execution time: {execution_time:.2f} seconds")
        
        print(f"\n✅ Live simulation completed successfully!")
        return True
        
    except Exception as e:
        execution_time = time.time() - start_time
        print(f"\n❌ Live simulation failed!")
        print(f"⏱️ Execution time: {execution_time:.2f} seconds")
        print(f"❌ Error: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        return False

async def main():
    """Main function."""
    parser = argparse.ArgumentParser(description='Test strategy with live data simulation')
    parser.add_argument('strategy_name', help='Name of the strategy to test')
    parser.add_argument('--duration', '-d', type=int, default=10, help='Duration in minutes (default: 10)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    try:
        success = await test_strategy_live_simulation(
            args.strategy_name,
            duration_minutes=args.duration,
            verbose=args.verbose
        )
        
        if success:
            print(f"\n🎉 Strategy '{args.strategy_name}' live simulation successful!")
            sys.exit(0)
        else:
            print(f"\n💥 Strategy '{args.strategy_name}' live simulation failed.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n⚠️ Simulation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Simulation failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
