#!/usr/bin/env python3
"""
Script to import all strategies and check the registry.
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def import_all_strategies():
    """Import all strategy modules to register them."""
    print("🔧 Importing all strategies...")
    
    # List of strategy modules to import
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
    
    imported_count = 0
    
    for module_name in strategy_modules:
        try:
            print(f"  📦 Importing {module_name}...")
            __import__(module_name)
            imported_count += 1
            print(f"    ✅ Successfully imported {module_name}")
        except Exception as e:
            print(f"    ❌ Failed to import {module_name}: {e}")
    
    print(f"\n📊 Import Summary:")
    print(f"  Total modules: {len(strategy_modules)}")
    print(f"  Successfully imported: {imported_count}")
    print(f"  Failed: {len(strategy_modules) - imported_count}")
    
    # Check registry
    try:
        from core.registry import StrategyRegistry
        registered_strategies = StrategyRegistry.list()
        print(f"\n📋 Registered Strategies ({len(registered_strategies)}):")
        for i, strategy in enumerate(registered_strategies, 1):
            print(f"  {i:2d}. {strategy}")
    except Exception as e:
        print(f"❌ Failed to check registry: {e}")
    
    return imported_count

if __name__ == "__main__":
    import_all_strategies()
