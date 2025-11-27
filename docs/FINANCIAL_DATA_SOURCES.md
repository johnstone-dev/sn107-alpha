# Financial Data Sources & Integration Guide

## Overview

The project uses a **multi-source financial data fetching strategy** with automatic fallback mechanisms. This ensures robustness and prevents single-point-of-failure issues.

## Data Source Hierarchy

```
1. Primary: TigerAlpha API (https://api.tigeralpha.ai)
   ↓ (if unavailable)
2. Secondary: Alpha Vantage (https://www.alphavantage.co)
   ↓ (if unavailable)
3. Tertiary: Yahoo Finance (https://query1.finance.yahoo.com)
```

## Data Sources

### 1. TigerAlpha API (Primary)
**Status**: Custom/Proprietary  
**Cost**: Included with subnet  
**Rate Limit**: Depends on subscription  
**Data Types**: Comprehensive company intelligence  
**Pros**:
- Tailored to subnet needs
- Full control over data quality
- Includes crypto holdings analysis

**Cons**:
- Requires API key (contact Discord)
- Single point of failure without fallback

**Setup**:
```bash
CRYPTO_HOLDINGS_URL="https://api.tigeralpha.ai"
CRYPTO_HOLDINGS_API_KEY="your-key-here"
```

### 2. Alpha Vantage (Fallback #1)
**Website**: https://www.alphavantage.co  
**Cost**: Free (5 req/min), Paid plans available  
**Rate Limit**: 5 requests/minute (free tier)  
**Data Types**: Stock quotes, technical indicators, fundamentals  
**Pros**:
- Free tier sufficient for most use cases
- Reliable real-time stock data
- No complex authentication

**Cons**:
- 5 req/min limit (free tier)
- Limited to stocks (no crypto)

**Setup**:
1. Sign up: https://www.alphavantage.co/api/#
2. Get your free API key
3. Add to `.env`:
```bash
ALPHA_VANTAGE_API_KEY="your-key-here"
```

### 3. Yahoo Finance (Fallback #2)
**Website**: https://finance.yahoo.com  
**Cost**: Free  
**Rate Limit**: Unofficial (use responsibly)  
**Data Types**: Stock fundamentals, market data, company info  
**Pros**:
- Completely free, no key required
- Comprehensive fundamental data
- Works for validation

**Cons**:
- Unofficial API (not guaranteed stable)
- May get rate limited if abused
- HTML parsing fallback only

**Setup**: No setup required (built-in fallback)

## Implementation Details

### Module: `analysis/financial_data_fetcher.py`

**Main class**: `FinancialDataFetcher`

**Key methods**:
```python
# Fetch price data (prioritizes Alpha Vantage, falls back to Yahoo Finance)
await fetcher.get_financial_data("AAPL", data_type="price")

# Fetch fundamentals (prioritizes Yahoo Finance, falls back to Alpha Vantage)
await fetcher.get_financial_data("MSFT", data_type="fundamentals")

# Validate if ticker exists
is_valid = await fetcher.validate_ticker("TSLA")
```

**Data types supported**:
- `"price"` - Real-time stock price
- `"fundamentals"` - Financial metrics (P/E ratio, market cap, etc.)
- `"news"` - News sentiment (coming soon)
- `"sentiment"` - Social sentiment analysis (coming soon)

### Integration in CompanyIntelligenceProvider

```python
# In miners/intelligence_provider.py
from analysis.financial_data_fetcher import FinancialDataFetcher

class CompanyIntelligenceProvider:
    def __init__(self, api_manager):
        # ... existing code ...
        self.financial_fetcher = FinancialDataFetcher(
            alpha_vantage_key=config.ALPHA_VANTAGE_API_KEY
        )
```

## Usage Examples

### Example 1: Get Real-Time Stock Price

```python
from analysis.financial_data_fetcher import FinancialDataFetcher
import asyncio

async def get_apple_price():
    fetcher = FinancialDataFetcher()
    data = await fetcher.get_financial_data("AAPL", data_type="price")
    
    if data["success"]:
        print(f"AAPL Price: ${data['price']}")
        print(f"Change: {data['changePercent']}%")
        print(f"Source: {data['source']}")
    else:
        print(f"Error: {data['error']}")

asyncio.run(get_apple_price())
```

### Example 2: Get Financial Metrics

```python
async def get_company_fundamentals():
    fetcher = FinancialDataFetcher()
    data = await fetcher.get_financial_data("MSFT", data_type="fundamentals")
    
    if data["success"]:
        print(f"Company: {data['companyName']}")
        print(f"Market Cap: ${data['marketCap']:,.0f}")
        print(f"P/E Ratio: {data['pe_ratio']}")
        print(f"Sector: {data['sector']}")
    else:
        print(f"Error: {data['error']}")

asyncio.run(get_company_fundamentals())
```

### Example 3: Validate Ticker Before Processing

```python
async def validate_and_fetch():
    fetcher = FinancialDataFetcher()
    
    tickers = ["AAPL", "INVALID123", "MSFT"]
    
    for ticker in tickers:
        if await fetcher.validate_ticker(ticker):
            data = await fetcher.get_financial_data(ticker)
            print(f"✅ {ticker}: {data['companyName']}")
        else:
            print(f"❌ {ticker}: Invalid ticker")

asyncio.run(validate_and_fetch())
```

## Response Format

### Success Response

```json
{
  "success": true,
  "source": "yfinance",
  "ticker": "AAPL",
  "companyName": "Apple Inc.",
  "price": 195.50,
  "marketCap": 3050000000000,
  "pe_ratio": 28.5,
  "revenue": 394328000000,
  "profit_margin": 0.25,
  "sector": "Technology",
  "timestamp": "2025-11-27T12:30:00Z",
  "raw": {}
}
```

### Error Response

```json
{
  "success": false,
  "error": "Could not fetch price data from any source",
  "ticker": "INVALID",
  "source": null
}
```

## Configuration

### Environment Variables

```bash
# Required
CRYPTO_HOLDINGS_URL=https://api.tigeralpha.ai
CRYPTO_HOLDINGS_API_KEY=your-key

# Optional (for enhanced fallback)
ALPHA_VANTAGE_API_KEY=your-key
FINNHUB_API_KEY=your-key
```

### Cache Configuration

```python
# In config.py
CACHE_TTL=300  # Cache expires after 5 minutes
```

## Best Practices

### 1. API Key Management
- Never commit API keys to git
- Use `.env` files and `.gitignore`
- Rotate keys periodically
- Use environment-specific keys (dev vs production)

### 2. Rate Limiting
- Respect Alpha Vantage's 5 req/min limit
- Implement request queuing for high volume
- Use caching to reduce API calls

### 3. Error Handling
- Always check `response["success"]` before using data
- Log errors for monitoring
- Implement retry logic (already built-in)

### 4. Data Validation
- Validate ticker format before API calls
- Check data types (price should be float, etc.)
- Handle missing fields gracefully

## Getting API Keys

### Alpha Vantage (Free)
1. Visit: https://www.alphavantage.co/api/#
2. Enter your email
3. Receive key immediately via email
4. Free tier: 5 requests/minute, daily limit
5. Paid tiers: Higher limits available

### TigerAlpha (Subnet-specific)
1. Join Bittensor Discord: https://discord.gg/bittensor
2. Go to #channel-107-alpha
3. Contact subnet owner for API credentials

## Troubleshooting

### "Alpha Vantage API key not configured"
**Solution**: Set `ALPHA_VANTAGE_API_KEY` in `.env` or remove it to use fallback

### "Rate limit exceeded"
**Solution**: Implement request batching or upgrade Alpha Vantage plan

### "Invalid response from Yahoo Finance"
**Solution**: 
- Ticker may not exist
- Check ticker spelling
- Yahoo Finance may be blocking requests (try with User-Agent header)

### "All data sources failed"
**Solution**:
1. Check internet connectivity
2. Verify API keys are correct
3. Check if ticker is valid
4. Review logs for specific errors

## Future Enhancements

Planned additions:
- [ ] Finnhub integration (news & sentiment)
- [ ] IEX Cloud integration (institutional data)
- [ ] Crypto data sources (CoinGecko, CoinMarketCap)
- [ ] News sentiment analysis
- [ ] ML-based data quality scoring
- [ ] Historical data caching
- [ ] Batch API calls optimization

## Contributing

To add new data sources:

1. Create new method in `FinancialDataFetcher`:
```python
async def _fetch_from_newsapi(self, ticker: str) -> Dict:
    # Implementation
    return {"success": True, ...}
```

2. Update `get_financial_data()` to use new source

3. Add configuration to `.env` and `config.py`

4. Add tests in `tests/test_financial_fetcher.py`

## References

- Alpha Vantage Docs: https://www.alphavantage.co/documentation/
- Yahoo Finance: https://finance.yahoo.com
- Bittensor Docs: https://docs.bittensor.com
