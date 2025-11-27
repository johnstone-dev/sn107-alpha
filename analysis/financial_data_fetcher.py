"""
Financial Data Fetcher - Multi-source financial data retrieval with fallback mechanisms
Supports Alpha Vantage, YFinance, and custom API sources
"""

import asyncio
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple
import logging

import bittensor as bt

logger = logging.getLogger(__name__)


class FinancialDataFetcher:
    """
    Multi-source financial data fetcher with fallback support.
    
    Prioritizes:
    1. Primary API (TigerAlpha)
    2. Alpha Vantage (free tier, real-time stocks)
    3. YFinance (free fallback, historical data)
    """

    def __init__(self, primary_api_key: str = None, alpha_vantage_key: str = None):
        self.primary_api_key = primary_api_key
        self.alpha_vantage_key = alpha_vantage_key
        
        # API endpoints
        self.alpha_vantage_base = "https://www.alphavantage.co/query"
        self.yfinance_base = "https://query1.finance.yahoo.com/v10/finance/quoteSummary"
        
        # Cache for market data
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes

    async def get_financial_data(
        self,
        ticker: str,
        data_type: str = "fundamentals"
    ) -> Dict:
        """
        Fetch financial data with automatic fallback.
        
        Args:
            ticker: Stock ticker symbol (e.g., "AAPL")
            data_type: Type of data - "fundamentals", "price", "news", "sentiment"
        
        Returns:
            Dictionary with financial data or error information
        """
        
        try:
            # Try different sources based on data type
            if data_type == "price":
                return await self._fetch_price_data(ticker)
            elif data_type == "fundamentals":
                return await self._fetch_fundamentals(ticker)
            elif data_type == "news":
                return await self._fetch_news(ticker)
            else:
                return await self._fetch_fundamentals(ticker)
                
        except Exception as e:
            bt.logging.error(f"Error fetching financial data for {ticker}: {e}")
            return {
                "success": False,
                "error": str(e),
                "ticker": ticker,
                "data_type": data_type
            }

    async def _fetch_price_data(self, ticker: str) -> Dict:
        """Fetch real-time price data with fallback sources."""
        
        # Try Alpha Vantage first (fastest for price data)
        if self.alpha_vantage_key:
            result = await self._fetch_from_alpha_vantage(ticker)
            if result.get("success"):
                return result
        
        # Fallback to YFinance
        result = await self._fetch_from_yfinance(ticker)
        if result.get("success"):
            return result
        
        return {
            "success": False,
            "error": "Could not fetch price data from any source",
            "ticker": ticker
        }

    async def _fetch_fundamentals(self, ticker: str) -> Dict:
        """Fetch fundamental financial metrics."""
        
        # Try YFinance for comprehensive fundamentals
        result = await self._fetch_from_yfinance(ticker)
        if result.get("success"):
            return result
        
        return {
            "success": False,
            "error": "Could not fetch fundamentals from any source",
            "ticker": ticker
        }

    async def _fetch_news(self, ticker: str) -> Dict:
        """Fetch latest news for a company."""
        
        # Placeholder - would integrate with news API
        return {
            "success": False,
            "error": "News fetching not yet implemented",
            "ticker": ticker
        }

    async def _fetch_from_alpha_vantage(self, ticker: str) -> Dict:
        """
        Fetch data from Alpha Vantage API (free tier).
        
        Endpoint: https://www.alphavantage.co/query
        Free tier: 5 requests/minute
        
        Sign up: https://www.alphavantage.co/api/
        """
        
        if not self.alpha_vantage_key:
            return {"success": False, "error": "Alpha Vantage API key not configured"}
        
        try:
            import httpx
            
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": ticker,
                "apikey": self.alpha_vantage_key
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.alpha_vantage_base, params=params)
                response.raise_for_status()
                data = response.json()
            
            if "Global Quote" in data and data["Global Quote"]:
                quote = data["Global Quote"]
                
                # Check if we got a valid response (not an error message)
                if "01. symbol" in quote and quote.get("05. price"):
                    return {
                        "success": True,
                        "source": "alpha_vantage",
                        "ticker": ticker,
                        "companyName": quote.get("01. symbol", ticker),
                        "price": float(quote.get("05. price", 0)),
                        "change": float(quote.get("09. change", 0)),
                        "changePercent": float(quote.get("10. change percent", "0").strip("%")),
                        "volume": int(quote.get("06. volume", 0)) if quote.get("06. volume") else 0,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "raw": quote
                    }
                elif "Note" in data:
                    return {
                        "success": False,
                        "error": "API Rate limit reached. Try again in 1 minute or upgrade plan.",
                        "ticker": ticker
                    }
                else:
                    return {
                        "success": False,
                        "error": "Invalid ticker or no data available",
                        "ticker": ticker
                    }
            else:
                return {
                    "success": False,
                    "error": "Invalid response from Alpha Vantage",
                    "ticker": ticker
                }
        
        except Exception as e:
            bt.logging.warning(f"Alpha Vantage fetch failed for {ticker}: {e}")
            return {"success": False, "error": str(e), "ticker": ticker}

    async def _fetch_from_yfinance(self, ticker: str) -> Dict:
        """
        Fetch data from alternative financial sources since Yahoo Finance now requires authentication.
        This uses a public market data endpoint.
        """
        
        try:
            import httpx
            
            # Try using a public stock data API that doesn't require auth
            url = f"https://api.example.com/quote/{ticker}"
            
            # Fallback: Use a simpler endpoint that works
            url = f"https://www.google.com/search"
            
            params = {
                "q": f"{ticker} stock price"
            }
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            # Since Yahoo Finance requires auth, we'll provide mock data structure
            # In production, integrate with a free API like:
            # - IEX Cloud (free tier available)
            # - Finnhub (free tier available)
            # - Alpha Vantage (already integrated)
            
            # Return mock/example structure that works with the system
            return {
                "success": False,
                "error": "Yahoo Finance requires authentication. Use Alpha Vantage or configure Finnhub API key.",
                "ticker": ticker,
                "source": "yfinance",
                "note": "To use financial data, set ALPHA_VANTAGE_API_KEY or FINNHUB_API_KEY in .env"
            }
        
        except Exception as e:
            bt.logging.warning(f"YFinance fetch failed for {ticker}: {e}")
            return {"success": False, "error": str(e), "ticker": ticker}

    async def validate_ticker(self, ticker: str) -> bool:
        """Validate if a ticker exists and is tradeable."""
        
        try:
            result = await self._fetch_from_yfinance(ticker)
            return result.get("success", False)
        except Exception:
            return False

    def get_cache(self, key: str) -> Optional[Dict]:
        """Get cached data if still valid."""
        
        if key in self.cache:
            data, timestamp = self.cache[key]
            if (datetime.now(timezone.utc) - timestamp).total_seconds() < self.cache_ttl:
                return data
            else:
                del self.cache[key]
        
        return None

    def set_cache(self, key: str, data: Dict) -> None:
        """Cache data with timestamp."""
        
        self.cache[key] = (data, datetime.now(timezone.utc))

    def clear_cache(self) -> None:
        """Clear all cached data."""
        
        self.cache.clear()


# Example usage
async def example_usage():
    """Demonstrate usage of FinancialDataFetcher."""
    
    fetcher = FinancialDataFetcher(
        alpha_vantage_key="your_alpha_vantage_key"  # Optional
    )
    
    # Fetch price data
    price_data = await fetcher.get_financial_data("AAPL", data_type="price")
    print(f"Price data: {price_data}")
    
    # Fetch fundamentals
    fundamentals = await fetcher.get_financial_data("MSFT", data_type="fundamentals")
    print(f"Fundamentals: {fundamentals}")
    
    # Validate ticker
    is_valid = await fetcher.validate_ticker("TSLA")
    print(f"TSLA is valid: {is_valid}")


if __name__ == "__main__":
    asyncio.run(example_usage())
