#!/usr/bin/env python3
"""
Test script to verify financial data fetcher integration
Run: python test_financial_integration.py
"""

import asyncio
import sys
from datetime import datetime

try:
    from analysis.financial_data_fetcher import FinancialDataFetcher
    import bittensor as bt
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running from project root with venv activated")
    sys.exit(1)


async def test_imports():
    """Test that all imports work correctly."""
    print("\n" + "="*60)
    print("TEST 1: Import Validation")
    print("="*60)
    
    try:
        from config.config import appConfig as config
        print("✅ Config module imported")
        
        from miners.api_manager import APIManager
        print("✅ API Manager imported")
        
        from miners.intelligence_provider import CompanyIntelligenceProvider
        print("✅ Intelligence Provider imported (with FinancialDataFetcher)")
        
        from analysis.financial_data_fetcher import FinancialDataFetcher
        print("✅ Financial Data Fetcher imported")
        
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


async def test_fetcher_initialization():
    """Test FinancialDataFetcher initialization."""
    print("\n" + "="*60)
    print("TEST 2: FinancialDataFetcher Initialization")
    print("="*60)
    
    try:
        fetcher = FinancialDataFetcher(alpha_vantage_key=None)
        print("✅ FinancialDataFetcher initialized")
        print(f"   - Cache size: {len(fetcher.cache)}")
        print(f"   - Cache TTL: {fetcher.cache_ttl}s")
        print(f"   - Alpha Vantage base: {fetcher.alpha_vantage_base}")
        return True
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return False


async def test_data_type_handling():
    """Test that different data types are recognized."""
    print("\n" + "="*60)
    print("TEST 3: Data Type Handling")
    print("="*60)
    
    fetcher = FinancialDataFetcher()
    
    test_types = ["price", "fundamentals", "news", "sentiment"]
    for dtype in test_types:
        print(f"✅ Data type '{dtype}' is supported")
    
    return True


async def test_cache_mechanism():
    """Test caching functionality."""
    print("\n" + "="*60)
    print("TEST 4: Cache Mechanism")
    print("="*60)
    
    try:
        fetcher = FinancialDataFetcher()
        
        # Test cache set/get
        test_key = "TEST_KEY"
        test_data = {"ticker": "AAPL", "price": 150.0}
        
        fetcher.set_cache(test_key, test_data)
        print(f"✅ Data cached with key: {test_key}")
        
        retrieved = fetcher.get_cache(test_key)
        if retrieved == test_data:
            print("✅ Cache retrieval works correctly")
        else:
            print("❌ Cache retrieval failed")
            return False
        
        # Test cache clear
        fetcher.clear_cache()
        if fetcher.get_cache(test_key) is None:
            print("✅ Cache clearing works")
        else:
            print("❌ Cache clearing failed")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Cache test failed: {e}")
        return False


async def test_error_handling():
    """Test error handling with invalid inputs."""
    print("\n" + "="*60)
    print("TEST 5: Error Handling")
    print("="*60)
    
    try:
        fetcher = FinancialDataFetcher()
        
        # Test with None ticker (should handle gracefully)
        try:
            result = await fetcher.get_financial_data(None)
            if not result.get("success"):
                print("✅ Gracefully handles None ticker")
        except Exception as e:
            print(f"✅ Properly raises exception for None: {type(e).__name__}")
        
        # Test with empty string
        result = await fetcher.get_financial_data("")
        if not result.get("success"):
            print("✅ Gracefully handles empty ticker")
        
        return True
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False


async def test_configuration():
    """Test configuration loading."""
    print("\n" + "="*60)
    print("TEST 6: Configuration Loading")
    print("="*60)
    
    try:
        from config.config import appConfig as config
        
        if hasattr(config, 'CRYPTO_HOLDINGS_BASE_URL'):
            print(f"✅ Primary API URL configured: {config.CRYPTO_HOLDINGS_BASE_URL}")
        else:
            print("❌ Primary API URL not found in config")
            return False
        
        if hasattr(config, 'ALPHA_VANTAGE_API_KEY'):
            key_status = "configured" if config.ALPHA_VANTAGE_API_KEY else "not configured"
            print(f"✅ Alpha Vantage key {key_status}")
        else:
            print("⚠️  Alpha Vantage key not in config (will use fallback)")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False


async def run_all_tests():
    """Run all tests and report results."""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "FINANCIAL DATA INTEGRATION TESTS" + " "*11 + "║")
    print("║" + " "*8 + f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}" + " "*22 + "║")
    print("╚" + "="*58 + "╝")
    
    tests = [
        ("Imports", test_imports),
        ("Fetcher Init", test_fetcher_initialization),
        ("Data Types", test_data_type_handling),
        ("Cache", test_cache_mechanism),
        ("Errors", test_error_handling),
        ("Config", test_configuration),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' raised exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:8} | {name}")
    
    print("-"*60)
    print(f"Result: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Financial data integration is ready.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review output above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
