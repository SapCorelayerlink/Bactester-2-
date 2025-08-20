import pandas as pd
import numpy as np
from core.base import StrategyBase
from core.registry import StrategyRegistry

@StrategyRegistry.register("BB5EMASimpleStrategy")
class BB5EMASimpleStrategy(StrategyBase):
    """
    Simplified Bollinger Band & 5-EMA Strategy with more relaxed entry conditions.
    This version should generate more trading signals while maintaining risk management.
    """
    
    def __init__(self, name: str, broker: 'BrokerBase', params: dict = None):
        super().__init__(name, broker, params)
        
        # Strategy parameters (simplified and more aggressive)
        self.bb_length = self.params.get('bb_length', 15)  # Shorter for more signals
        self.bb_std = self.params.get('bb_std', 1.2)      # Tighter bands
        self.ema_length = self.params.get('ema_length', 5)
        self.extra_sl = self.params.get('extra_sl', False)
        self.sl_buffer = self.params.get('sl_buffer', 3)   # Smaller buffer
        self.rrr_bb = self.params.get('rrr_bb', 2)        # Lower RRR for realistic targets
        self.rrr_combined = self.params.get('rrr_combined', 2)
        self.candle_condition = self.params.get('candle_condition', False)  # Disabled by default
        self.show_signals = self.params.get('show_signals', True)
        
        # Trading parameters
        self.symbol = self.params.get('symbol', 'AAPL')
        self.timeframe = self.params.get('timeframe', '15min')  # Default to 15min
        self.quantity = self.params.get('quantity', 100)
        
        # State variables
        self.position = 0  # 0 = no position, 1 = long, -1 = short
        self.entry_price = 0.0
        self.entry_time = None
        self.in_long = False
        self.long_entry_price = 0.0
        self.sl = 0.0
        self.tp = 0.0
        
        # Data storage
        self.price_data = []

    async def init(self):
        """Initialize the strategy by pre-loading historical data."""
        print(f"Initializing {self.name} Simplified Bollinger + 5EMA strategy")
        print(f"Parameters: BB Length({self.bb_length}), BB Std({self.bb_std})")
        print(f"EMA Length: {self.ema_length}, Extra SL: {self.extra_sl}")
        print(f"RRR BB: {self.rrr_bb}, RRR Combined: {self.rrr_combined}")
        print(f"Symbol: {self.symbol}, Timeframe: {self.timeframe}")
        print(f"{self.name}: Initialization complete.")

    def calculate_indicators(self, df):
        """Calculate Bollinger Bands and EMA indicators."""
        df = df.copy()
        
        # Handle column name mapping
        for lower_col, upper_col in [('high', 'High'), ('low', 'Low'), ('close', 'Close'), 
                                   ('volume', 'Volume'), ('timestamp', 'Timestamp')]:
            if upper_col in df.columns and lower_col not in df.columns:
                df[lower_col] = df[upper_col]
        
        # Bollinger Bands
        df['basis_bb'] = df['close'].rolling(self.bb_length).mean()
        df['std_bb'] = df['close'].rolling(self.bb_length).std()
        df['upper_bb'] = df['basis_bb'] + self.bb_std * df['std_bb']
        df['lower_bb'] = df['basis_bb'] - self.bb_std * df['std_bb']

        # 5-period EMA
        df['ema5'] = df['close'].ewm(span=self.ema_length, adjust=False).mean()
        
        return df

    async def on_bar(self, bar_data: pd.Series):
        """Process each new bar and execute trading logic with simplified conditions."""
        # Extract bar data
        current_price = bar_data.get('close') or bar_data.get('Close')
        current_time = bar_data.get('timestamp') or bar_data.get('Timestamp')
        high = bar_data.get('high') or bar_data.get('High')
        low = bar_data.get('low') or bar_data.get('Low')
        
        # Add to price data
        self.price_data.append({
            'timestamp': current_time,
            'open': bar_data.get('open') or bar_data.get('Open'),
            'high': high,
            'low': low,
            'close': current_price,
            'volume': bar_data.get('volume') or bar_data.get('Volume', 100)
        })
        
        # Need enough data for indicators
        if len(self.price_data) < self.bb_length:
            return
        
        # Convert to DataFrame for indicator calculation
        df = pd.DataFrame(self.price_data)
        df = self.calculate_indicators(df)
        
        # Get current and previous values
        if len(df) < 2:
            return
            
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        
        # SIMPLIFIED ENTRY CONDITIONS - More signals
        
        # 1. Price near lower Bollinger Band (within 0.5% of the band)
        near_lower_bb = curr['close'] <= curr['lower_bb'] * 1.005
        
        # 2. Price above 5-EMA (trend following)
        above_ema = curr['close'] > curr['ema5']
        
        # 3. Price bouncing from lower BB (current close > previous close)
        bouncing = curr['close'] > prev['close']
        
        # 4. Volume confirmation (optional)
        volume_ok = True  # Can be enhanced with volume analysis
        
        # Combined buy condition (much more relaxed)
        cond_buy = near_lower_bb and above_ema and bouncing and volume_ok
        
        # Alternative: Pure Bollinger Band bounce
        pure_bb_buy = (curr['close'] <= curr['lower_bb'] * 1.01 and 
                      curr['close'] > prev['close'] and 
                      curr['close'] > curr['ema5'])
        
        # SIMPLIFIED EXIT CONDITIONS
        
        # 1. Price near upper Bollinger Band
        near_upper_bb = curr['close'] >= curr['upper_bb'] * 0.995
        
        # 2. Price below 5-EMA
        below_ema = curr['close'] < curr['ema5']
        
        # 3. Price falling (current close < previous close)
        falling = curr['close'] < prev['close']
        
        # Combined sell condition
        cond_sell = near_upper_bb and (below_ema or falling)
        
        # Alternative: Pure Bollinger Band exit
        pure_bb_sell = (curr['close'] >= curr['upper_bb'] * 0.99 and 
                       curr['close'] < prev['close'])

        # Entry logic
        if not self.in_long:
            if cond_buy or pure_bb_buy:
                self.in_long = True
                self.long_entry_price = current_price
                
                # Simplified stop-loss: below the lower BB
                self.sl = curr['lower_bb'] - (self.sl_buffer if self.extra_sl else 0)
                
                # Simplified take-profit: based on RRR
                self.tp = self.long_entry_price + (self.long_entry_price - self.sl) * self.rrr_combined
                
                # Update state
                self.position = 1
                self.entry_price = current_price
                self.entry_time = current_time
                
                # Place order
                try:
                    order = {
                        'symbol': self.symbol,
                        'qty': self.quantity,
                        'side': 'BUY',
                        'order_type': 'market'
                    }
                    await self.broker.place_order(order)
                    print(f"{current_time}: BB5EMA SIMPLE LONG ENTRY for {self.symbol} at {current_price:.2f}")
                    print(f"  Stop Loss: {self.sl:.2f}, Take Profit: {self.tp:.2f}")
                except Exception as e:
                    print(f"{self.name}: Failed to place BB5EMA SIMPLE LONG order: {e}")

        # Exit logic
        if self.in_long:
            # Stop-loss hit
            if low <= self.sl:
                pnl = (current_price - self.entry_price) * self.quantity
                
                try:
                    order = {
                        'symbol': self.symbol,
                        'qty': self.quantity,
                        'side': 'SELL',
                        'order_type': 'market'
                    }
                    await self.broker.place_order(order)
                    
                    self.record_trade(
                        entry_time=self.entry_time,
                        exit_time=current_time,
                        symbol=self.symbol,
                        quantity=self.quantity,
                        side='long',
                        entry_price=self.entry_price,
                        exit_price=current_price,
                        pnl=pnl
                    )
                    
                    self.current_equity += pnl
                    print(f"{current_time}: BB5EMA SIMPLE STOP LOSS for {self.symbol} at {current_price:.2f}, PnL: {pnl:.2f}")
                    
                except Exception as e:
                    print(f"{self.name}: Failed to place BB5EMA SIMPLE STOP LOSS order: {e}")
                
                # Reset position
                self.in_long = False
                self.position = 0
                self.entry_price = 0.0
                self.entry_time = None
                
            # Take-profit hit
            elif high >= self.tp:
                pnl = (current_price - self.entry_price) * self.quantity
                
                try:
                    order = {
                        'symbol': self.symbol,
                        'qty': self.quantity,
                        'side': 'SELL',
                        'order_type': 'market'
                    }
                    await self.broker.place_order(order)
                    
                    self.record_trade(
                        entry_time=self.entry_time,
                        exit_time=current_time,
                        symbol=self.symbol,
                        quantity=self.quantity,
                        side='long',
                        entry_price=self.entry_price,
                        exit_price=current_price,
                        pnl=pnl
                    )
                    
                    self.current_equity += pnl
                    print(f"{current_time}: BB5EMA SIMPLE TAKE PROFIT for {self.symbol} at {current_price:.2f}, PnL: {pnl:.2f}")
                    
                except Exception as e:
                    print(f"{self.name}: Failed to place BB5EMA SIMPLE TAKE PROFIT order: {e}")
                
                # Reset position
                self.in_long = False
                self.position = 0
                self.entry_price = 0.0
                self.entry_time = None
                
            # Signal-based exit
            elif cond_sell or pure_bb_sell:
                pnl = (current_price - self.entry_price) * self.quantity
                
                try:
                    order = {
                        'symbol': self.symbol,
                        'qty': self.quantity,
                        'side': 'SELL',
                        'order_type': 'market'
                    }
                    await self.broker.place_order(order)
                    
                    self.record_trade(
                        entry_time=self.entry_time,
                        exit_time=current_time,
                        symbol=self.symbol,
                        quantity=self.quantity,
                        side='long',
                        entry_price=self.entry_price,
                        exit_price=current_price,
                        pnl=pnl
                    )
                    
                    self.current_equity += pnl
                    print(f"{current_time}: BB5EMA SIMPLE SIGNAL EXIT for {self.symbol} at {current_price:.2f}, PnL: {pnl:.2f}")
                    
                except Exception as e:
                    print(f"{self.name}: Failed to place BB5EMA SIMPLE SIGNAL EXIT order: {e}")
                
                # Reset position
                self.in_long = False
                self.position = 0
                self.entry_price = 0.0
                self.entry_time = None

    def get_results(self):
        """Get strategy results."""
        initial_equity = getattr(self, 'initial_equity', 0)
        return {
            'trades': getattr(self, 'trades', []),
            'total_pnl': getattr(self, 'current_equity', 0) - initial_equity,
            'total_trades': len(getattr(self, 'trades', [])),
            'winning_trades': len([t for t in getattr(self, 'trades', []) if t.get('pnl', 0) > 0]),
            'losing_trades': len([t for t in getattr(self, 'trades', []) if t.get('pnl', 0) < 0])
        }
