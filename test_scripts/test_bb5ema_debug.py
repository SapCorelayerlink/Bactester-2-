#!/usr/bin/env python3
"""
Debug script for BB5EMA Strategy to understand why no trades are being executed.
This script will help identify if the issue is with data, parameters, or trading conditions.
"""

import asyncio
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Add the parent directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from strategies.Bollinger_5EMA import BB5EMAStrategy
from brokers.paper_broker import PaperBroker

async def test_bb5ema_strategy():
    """Test the BB5EMA strategy with different parameters and timeframes."""
    
    print("=== BB5EMA Strategy Debug Test ===\n")
    
    # Test different parameter combinations
    test_configs = [
        {
            'name': 'Conservative BB5EMA',
            'params': {
                'symbol': 'SPY',
                'timeframe': '15min',
                'quantity': 100,
                'bb_length': 20,
                'bb_std': 1.5,
                'ema_length': 5,
                'extra_sl': False,
                'sl_buffer': 5,
                'rrr_bb': 4,
                'rrr_combined': 3,
                'candle_condition': False,  # Disable candle condition for more signals
                'show_signals': True
            }
        },
        {
            'name': 'Aggressive BB5EMA',
            'params': {
                'symbol': 'SPY',
                'timeframe': '15min',
                'quantity': 100,
                'bb_length': 10,  # Shorter BB for more signals
                'bb_std': 1.0,    # Tighter bands
                'ema_length': 5,
                'extra_sl': False,
                'sl_buffer': 5,
                'rrr_bb': 2,      # Lower RRR for more realistic targets
                'rrr_combined': 2,
                'candle_condition': False,
                'show_signals': True
            }
        },
        {
            'name': 'Pure BB Strategy',
            'params': {
                'symbol': 'SPY',
                'timeframe': '15min',
                'quantity': 100,
                'bb_length': 15,
                'bb_std': 1.2,
                'ema_length': 5,
                'extra_sl': False,
                'sl_buffer': 5,
                'rrr_bb': 3,
                'rrr_combined': 3,
                'candle_condition': False,
                'show_signals': True
            }
        }
    ]
    
    for config in test_configs:
        print(f"\n--- Testing {config['name']} ---")
        
        # Create broker and strategy
        broker = PaperBroker("PaperBroker")
        strategy = BB5EMAStrategy(config['name'], broker, config['params'])
        
        # Initialize strategy
        await strategy.init()
        
        # Create some sample data to test the conditions
        print(f"\nTesting with sample data...")
        
        # Generate sample data that should trigger signals
        sample_data = generate_sample_data_for_signals()
        
        # Test the strategy with sample data
        signal_count = 0
        for i, bar in enumerate(sample_data):
            await strategy.on_bar(bar)
            
            # Check if we have enough data and if signals were generated
            if len(strategy.price_data) >= strategy.bb_length:
                df = pd.DataFrame(strategy.price_data)
                df = strategy.calculate_indicators(df)
                
                if len(df) >= 2:
                    curr = df.iloc[-1]
                    prev = df.iloc[-2]
                    
                    # Check conditions
                    cond_buy_bb = prev['low'] < prev['lower_bb'] and curr['high'] > curr['lower_bb']
                    cond_buy_ema = prev['low'] < prev['ema5'] and curr['high'] > curr['ema5']
                    cond_buy = cond_buy_bb and cond_buy_ema
                    
                    pure_bb_buy = prev['low'] < prev['lower_bb'] and curr['high'] > curr['lower_bb']
                    
                    if cond_buy or pure_bb_buy:
                        signal_count += 1
                        print(f"  Signal detected at bar {i}: Combined={cond_buy}, Pure BB={pure_bb_buy}")
                        print(f"    Price: {curr['close']:.2f}, Lower BB: {curr['lower_bb']:.2f}, EMA5: {curr['ema5']:.2f}")
        
        print(f"Total signals detected: {signal_count}")
        
        # Test with real market data
        print(f"\nTesting with real market data...")
        try:
            # Get recent data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            data = await broker.get_historical_data(
                symbol=config['params']['symbol'],
                timeframe=config['params']['timeframe'],
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d')
            )
            
            if data is not None and not data.empty:
                print(f"  Fetched {len(data)} bars of real data")
                
                # Reset strategy state
                strategy.price_data = []
                strategy.in_long = False
                strategy.position = 0
                
                # Run strategy on real data
                real_signal_count = 0
                for timestamp, bar in data.iterrows():
                    bar_with_ts = bar.copy()
                    bar_with_ts['timestamp'] = timestamp
                    await strategy.on_bar(bar_with_ts)
                    
                    # Count signals
                    if len(strategy.price_data) >= strategy.bb_length:
                        df = pd.DataFrame(strategy.price_data)
                        df = strategy.calculate_indicators(df)
                        
                        if len(df) >= 2:
                            curr = df.iloc[-1]
                            prev = df.iloc[-2]
                            
                            cond_buy_bb = prev['low'] < prev['lower_bb'] and curr['high'] > curr['lower_bb']
                            cond_buy_ema = prev['low'] < prev['ema5'] and curr['high'] > curr['ema5']
                            cond_buy = cond_buy_bb and cond_buy_ema
                            
                            pure_bb_buy = prev['low'] < prev['lower_bb'] and curr['high'] > curr['lower_bb']
                            
                            if cond_buy or pure_bb_buy:
                                real_signal_count += 1
                                if real_signal_count <= 5:  # Show first 5 signals
                                    print(f"    Signal at {timestamp}: Combined={cond_buy}, Pure BB={pure_bb_buy}")
                
                print(f"  Total real signals: {real_signal_count}")
            else:
                print("  No real data available")
                
        except Exception as e:
            print(f"  Error testing with real data: {e}")

def generate_sample_data_for_signals():
    """Generate sample data that should trigger BB5EMA signals."""
    data = []
    base_price = 100.0
    
    # Generate data that creates a "trap" scenario
    for i in range(50):
        if i < 20:
            # Normal price movement
            price_change = (i % 3 - 1) * 0.5
        elif i < 25:
            # Price drops below indicators (trap)
            price_change = -2.0
        elif i < 30:
            # Price recovers above indicators (signal)
            price_change = 3.0
        else:
            # Normal movement again
            price_change = (i % 3 - 1) * 0.3
        
        base_price += price_change
        
        bar = {
            'timestamp': datetime.now() + timedelta(minutes=15*i),
            'open': base_price - 0.1,
            'high': base_price + 0.2,
            'low': base_price - 0.2,
            'close': base_price,
            'volume': 1000
        }
        data.append(bar)
    
    return data

if __name__ == "__main__":
    asyncio.run(test_bb5ema_strategy())
