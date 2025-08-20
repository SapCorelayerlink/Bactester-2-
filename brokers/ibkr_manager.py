#!/usr/bin/env python3
"""
IBKR Manager for Paper Trading with IBKR Gateway
This module provides a comprehensive interface to Interactive Brokers for paper trading.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
import pandas as pd
from ib_insync import *
import config

logger = logging.getLogger(__name__)

class IBKRManager:
    """
    IBKR Manager for connecting to IBKR Gateway and managing paper trading.
    """
    
    def __init__(self, 
                 host: str = "127.0.0.1", 
                 port: int = 4002,  # Paper trading port
                 client_id: int = 1,
                 timeout: int = 20):
        """
        Initialize IBKR Manager.
        
        Args:
            host: IBKR Gateway host (default: 127.0.0.1)
            port: IBKR Gateway port (4002 for paper, 4001 for live)
            client_id: Client ID for connection
            timeout: Connection timeout in seconds
        """
        self.host = host
        self.port = port
        self.client_id = client_id
        self.timeout = timeout
        
        # IB connection
        self.ib = IB()
        self.is_connected = False
        self.connection_time = None
        
        # Data storage
        self.market_data = {}
        self.positions = {}
        self.orders = {}
        self.account_info = {}
        
        # Callbacks
        self.price_callbacks = []
        self.order_callbacks = []
        self.position_callbacks = []
        
        # Setup event handlers (commented out for now to avoid issues)
        # self._setup_event_handlers()
        
    def _setup_event_handlers(self):
        """Setup IB event handlers."""
        
        @self.ib.errorEvent
        def on_error(reqId, errorCode, errorString, contract):
            logger.error(f"IB Error {errorCode}: {errorString} (reqId: {reqId})")
            if contract:
                logger.error(f"Contract: {contract}")
        
        @self.ib.disconnectedEvent
        def on_disconnected():
            logger.warning("Disconnected from IBKR Gateway")
            self.is_connected = False
            self.connection_time = None
        
        @self.ib.connectedEvent
        def on_connected():
            logger.info("Connected to IBKR Gateway")
            self.is_connected = True
            self.connection_time = datetime.now()
        
        @self.ib.orderStatusEvent
        def on_order_status(trade):
            logger.info(f"Order Status: {trade.order.orderId} - {trade.orderStatus.status}")
            self.orders[trade.order.orderId] = {
                'order': trade.order,
                'status': trade.orderStatus,
                'contract': trade.contract
            }
            
            # Notify callbacks
            for callback in self.order_callbacks:
                try:
                    callback(trade)
                except Exception as e:
                    logger.error(f"Error in order callback: {e}")
        
        @self.ib.positionEvent
        def on_position(contract, position, account):
            logger.info(f"Position Update: {contract.symbol} - {position} shares")
            self.positions[contract.symbol] = {
                'contract': contract,
                'position': position,
                'account': account
            }
            
            # Notify callbacks
            for callback in self.position_callbacks:
                try:
                    callback(contract, position, account)
                except Exception as e:
                    logger.error(f"Error in position callback: {e}")
    
    async def connect(self) -> bool:
        """
        Connect to IBKR Gateway.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            logger.info(f"Connecting to IBKR Gateway at {self.host}:{self.port}")
            
            # Connect to IB using asyncio-compatible method
            def connect_sync():
                return self.ib.connect(
                    host=self.host,
                    port=self.port,
                    clientId=self.client_id,
                    timeout=self.timeout
                )
            
            # Run connection in thread to avoid event loop issues
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, connect_sync)
            
            # Wait for connection
            await asyncio.sleep(2)
            
            if self.ib.isConnected():
                logger.info("✅ Successfully connected to IBKR Gateway")
                self.is_connected = True
                self.connection_time = datetime.now()
                
                # Get account info
                await self._update_account_info()
                
                return True
            else:
                logger.error("❌ Failed to connect to IBKR Gateway")
                return False
                
        except Exception as e:
            logger.error(f"❌ Connection error: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from IBKR Gateway."""
        try:
            if self.ib.isConnected():
                self.ib.disconnect()
                logger.info("Disconnected from IBKR Gateway")
            self.is_connected = False
            self.connection_time = None
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")
    
    async def _update_account_info(self):
        """Update account information."""
        try:
            if not self.ib.isConnected():
                return
            
            # Get account summary
            account_summary = await self.ib.accountSummaryAsync()
            for item in account_summary:
                self.account_info[item.tag] = item.value
                
            logger.info("Account info updated")
            
        except Exception as e:
            logger.error(f"Error updating account info: {e}")
    
    async def get_account_info(self) -> Dict[str, Any]:
        """
        Get current account information.
        
        Returns:
            Dictionary with account information
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            await self._update_account_info()
            
            return {
                'account_id': self.account_info.get('AccountCode', 'Unknown'),
                'cash_balance': float(self.account_info.get('AvailableFunds', 0)),
                'equity': float(self.account_info.get('NetLiquidation', 0)),
                'buying_power': float(self.account_info.get('BuyingPower', 0)),
                'total_value': float(self.account_info.get('TotalCashValue', 0)),
                'unrealized_pnl': float(self.account_info.get('UnrealizedPnL', 0)),
                'realized_pnl': float(self.account_info.get('RealizedPnL', 0)),
                'margin_balance': float(self.account_info.get('FullMaintMarginReq', 0)),
                'currency': self.account_info.get('Currency', 'USD')
            }
            
        except Exception as e:
            logger.error(f"Error getting account info: {e}")
            return {}
    
    async def get_positions(self) -> List[Dict[str, Any]]:
        """
        Get current positions.
        
        Returns:
            List of position dictionaries
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            positions = await self.ib.positionsAsync()
            position_list = []
            
            for position in positions:
                pos_dict = {
                    'symbol': position.contract.symbol,
                    'exchange': position.contract.exchange,
                    'currency': position.contract.currency,
                    'position': position.position,
                    'avg_cost': position.avgCost,
                    'market_value': position.marketValue,
                    'unrealized_pnl': position.unrealizedPnL,
                    'realized_pnl': position.realizedPnL
                }
                position_list.append(pos_dict)
            
            return position_list
            
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
    
    async def get_open_orders(self) -> List[Dict[str, Any]]:
        """
        Get open orders.
        
        Returns:
            List of open order dictionaries
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            trades = await self.ib.tradesAsync()
            open_orders = []
            
            for trade in trades:
                if trade.orderStatus.status in ['Submitted', 'PreSubmitted', 'PendingSubmit']:
                    order_dict = {
                        'order_id': trade.order.orderId,
                        'symbol': trade.contract.symbol,
                        'action': trade.order.action,
                        'total_quantity': trade.order.totalQuantity,
                        'lmt_price': trade.order.lmtPrice,
                        'order_type': trade.order.orderType,
                        'status': trade.orderStatus.status,
                        'filled': trade.orderStatus.filled,
                        'remaining': trade.orderStatus.remaining,
                        'avg_fill_price': trade.orderStatus.avgFillPrice
                    }
                    open_orders.append(order_dict)
            
            return open_orders
            
        except Exception as e:
            logger.error(f"Error getting open orders: {e}")
            return []
    
    async def place_order(self, order_dict: Dict[str, Any]) -> Dict[str, Any]:
        """
        Place an order.
        
        Args:
            order_dict: Order details including symbol, qty, side, order_type, etc.
            
        Returns:
            Order result dictionary
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            symbol = order_dict['symbol']
            qty = order_dict['qty']
            side = order_dict['side']
            order_type = order_dict.get('order_type', 'MKT')
            limit_price = order_dict.get('limit_price')
            
            # Create contract
            contract = Stock(symbol, 'SMART', 'USD')
            
            # Create order
            if order_type == 'MKT':
                order = MarketOrder(side, qty)
            elif order_type == 'LMT':
                order = LimitOrder(side, qty, limit_price)
            elif order_type == 'STP':
                stop_price = order_dict.get('stop_price')
                order = StopOrder(side, qty, stop_price)
            else:
                raise ValueError(f"Unsupported order type: {order_type}")
            
            # Set order properties
            order.transmit = True
            order.eTradeOnly = False
            order.firmQuoteOnly = False
            
            # Place order
            trade = self.ib.placeOrder(contract, order)
            self.ib.sleep(1)  # Wait for order to be processed
            
            # Get order status
            order_status = trade.orderStatus
            
            result = {
                'order_id': order.orderId,
                'status': order_status.status,
                'filled': order_status.filled,
                'remaining': order_status.remaining,
                'avg_fill_price': order_status.avgFillPrice,
                'symbol': symbol,
                'side': side,
                'quantity': qty
            }
            
            logger.info(f"Order placed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return {'error': str(e)}
    
    async def cancel_order(self, order_id: int) -> Dict[str, Any]:
        """
        Cancel an order.
        
        Args:
            order_id: Order ID to cancel
            
        Returns:
            Cancellation result
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            # Find the order
            trades = await self.ib.tradesAsync()
            target_trade = None
            
            for trade in trades:
                if trade.order.orderId == order_id:
                    target_trade = trade
                    break
            
            if not target_trade:
                return {'error': f'Order {order_id} not found'}
            
            # Cancel the order
            self.ib.cancelOrder(target_trade.order)
            self.ib.sleep(1)
            
            return {
                'order_id': order_id,
                'status': 'Cancelled',
                'message': 'Order cancelled successfully'
            }
            
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return {'error': str(e)}
    
    async def get_historical_data(self, 
                                symbol: str, 
                                timeframe: str, 
                                start_date: str, 
                                end_date: str) -> pd.DataFrame:
        """
        Get historical data.
        
        Args:
            symbol: Stock symbol
            timeframe: Timeframe (e.g., '1 min', '1 hour', '1 day')
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with historical data
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            # Create contract
            contract = Stock(symbol, 'SMART', 'USD')
            
            # Convert timeframe to IB format
            if 'min' in timeframe:
                duration = timeframe
                bar_size = timeframe
            elif 'hour' in timeframe:
                duration = timeframe
                bar_size = timeframe
            elif 'day' in timeframe:
                duration = timeframe
                bar_size = timeframe
            else:
                duration = '1 D'
                bar_size = '1 day'
            
            # Get historical data
            bars = await self.ib.reqHistoricalDataAsync(
                contract,
                end_date,
                duration,
                bar_size,
                'TRADES',
                1,
                1,
                False,
                []
            )
            
            if not bars:
                return pd.DataFrame()
            
            # Convert to DataFrame
            data = []
            for bar in bars:
                data.append({
                    'date': bar.date,
                    'open': bar.open,
                    'high': bar.high,
                    'low': bar.low,
                    'close': bar.close,
                    'volume': bar.volume,
                    'wap': bar.wap,
                    'barCount': bar.barCount
                })
            
            df = pd.DataFrame(data)
            df.set_index('date', inplace=True)
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting historical data: {e}")
            return pd.DataFrame()
    
    async def stream_market_data(self, 
                               symbol: str, 
                               callback: Callable[[Dict[str, Any]], None],
                               data_type: str = 'trades'):
        """
        Stream live market data.
        
        Args:
            symbol: Stock symbol
            callback: Callback function for data updates
            data_type: Type of data ('trades', 'quotes', 'bars')
        """
        try:
            if not self.ib.isConnected():
                await self.connect()
            
            contract = Stock(symbol, 'SMART', 'USD')
            
            if data_type == 'trades':
                # Subscribe to trades
                self.ib.reqMktData(contract, '', False, False)
                
                @self.ib.pendingTickersEvent
                def on_ticker(tickers):
                    for ticker in tickers:
                        if ticker.contract.symbol == symbol:
                            data = {
                                'symbol': symbol,
                                'price': ticker.last,
                                'size': ticker.lastSize,
                                'bid': ticker.bid,
                                'ask': ticker.ask,
                                'bid_size': ticker.bidSize,
                                'ask_size': ticker.askSize,
                                'high': ticker.high,
                                'low': ticker.low,
                                'volume': ticker.volume,
                                'timestamp': datetime.now()
                            }
                            callback(data)
            
            elif data_type == 'quotes':
                # Subscribe to quotes
                self.ib.reqMktData(contract, '258', False, False)
                
                @self.ib.pendingTickersEvent
                def on_quote(tickers):
                    for ticker in tickers:
                        if ticker.contract.symbol == symbol:
                            data = {
                                'symbol': symbol,
                                'bid': ticker.bid,
                                'ask': ticker.ask,
                                'bid_size': ticker.bidSize,
                                'ask_size': ticker.askSize,
                                'timestamp': datetime.now()
                            }
                            callback(data)
            
            logger.info(f"Started streaming {data_type} for {symbol}")
            
        except Exception as e:
            logger.error(f"Error streaming market data: {e}")
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test the IBKR connection and basic functionality.
        
        Returns:
            Test results dictionary
        """
        results = {
            'connection': False,
            'account_info': False,
            'market_data': False,
            'order_placement': False,
            'errors': []
        }
        
        try:
            # Test 1: Connection
            logger.info("Testing IBKR connection...")
            if await self.connect():
                results['connection'] = True
                logger.info("✅ Connection test passed")
            else:
                results['errors'].append("Failed to connect to IBKR Gateway")
                return results
            
            # Test 2: Account Info
            logger.info("Testing account info retrieval...")
            account_info = await self.get_account_info()
            if account_info:
                results['account_info'] = True
                logger.info(f"✅ Account info test passed - Balance: ${account_info.get('cash_balance', 0):,.2f}")
            else:
                results['errors'].append("Failed to get account info")
            
            # Test 3: Market Data
            logger.info("Testing market data retrieval...")
            try:
                # Get historical data for AAPL
                df = await self.get_historical_data('AAPL', '1 day', '2024-01-01', '2024-01-02')
                if not df.empty:
                    results['market_data'] = True
                    logger.info(f"✅ Market data test passed - Retrieved {len(df)} bars")
                else:
                    results['errors'].append("No market data received")
            except Exception as e:
                results['errors'].append(f"Market data test failed: {e}")
            
            # Test 4: Order Placement (paper order)
            logger.info("Testing order placement...")
            try:
                # Place a paper order for 1 share of AAPL (will be cancelled immediately)
                order_result = await self.place_order({
                    'symbol': 'AAPL',
                    'qty': 1,
                    'side': 'BUY',
                    'order_type': 'LMT',
                    'limit_price': 1.0  # Very low price, won't fill
                })
                
                if 'order_id' in order_result:
                    results['order_placement'] = True
                    logger.info(f"✅ Order placement test passed - Order ID: {order_result['order_id']}")
                    
                    # Cancel the test order
                    await self.cancel_order(order_result['order_id'])
                    logger.info("Test order cancelled")
                else:
                    results['errors'].append(f"Order placement failed: {order_result.get('error', 'Unknown error')}")
            except Exception as e:
                results['errors'].append(f"Order placement test failed: {e}")
            
        except Exception as e:
            results['errors'].append(f"General test error: {e}")
        
        finally:
            # Disconnect
            await self.disconnect()
        
        return results

# Global instance
ibkr_manager = IBKRManager()

if __name__ == "__main__":
    async def main():
        """Test the IBKR manager."""
        print("🧪 TESTING IBKR MANAGER")
        print("=" * 50)
        
        # Test connection
        results = await ibkr_manager.test_connection()
        
        print("\n📊 TEST RESULTS:")
        print(f"Connection: {'✅ PASS' if results['connection'] else '❌ FAIL'}")
        print(f"Account Info: {'✅ PASS' if results['account_info'] else '❌ FAIL'}")
        print(f"Market Data: {'✅ PASS' if results['market_data'] else '❌ FAIL'}")
        print(f"Order Placement: {'✅ PASS' if results['order_placement'] else '❌ FAIL'}")
        
        if results['errors']:
            print("\n❌ ERRORS:")
            for error in results['errors']:
                print(f"  - {error}")
        else:
            print("\n🎉 ALL TESTS PASSED!")
    
    asyncio.run(main())
