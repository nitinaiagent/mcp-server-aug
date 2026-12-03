
import requests
import yfinance as yf

from mcp.server import MCPServer


# Initialize MCP server
mcp = MCPServer(
    name="crypto-stock",
    instructions="MCP server providing cryptocurrency and stock market data."
)


# =====================================================
# TOOL 1: GET CRYPTO PRICE
# =====================================================

@mcp.tool()
def get_crypto_price(crypto: str) -> str:
    """
    Get the current USD price of a cryptocurrency.

    Pass the CoinGecko coin ID or ticker symbol.
    Examples: bitcoin, ethereum, solana, BTC, ETH.
    """

    coin_id = crypto.strip().lower()

    aliases = {
        "btc": "bitcoin",
        "eth": "ethereum",
        "sol": "solana",
        "ada": "cardano",
        "xrp": "ripple",
        "doge": "dogecoin"
    }

    coin_id = aliases.get(coin_id, coin_id)

    url = "https://api.coingecko.com/api/v3/simple/price"

    try:
        response = requests.get(
            url,
            params={
                "ids": coin_id,
                "vs_currencies": "usd"
            },
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if coin_id not in data:
            return f"Cryptocurrency '{crypto}' not found."

        price = data[coin_id]["usd"]

        return f"{coin_id} price: ${price} USD"

    except requests.RequestException as e:
        return f"Error fetching crypto price: {str(e)}"

    except Exception as e:
        return f"Unexpected error: {str(e)}"


# =====================================================
# TOOL 2: GET STOCK PRICE
# =====================================================

@mcp.tool()
def get_stock_price(symbol: str) -> str:
    """
    Get the latest available stock price using Yahoo Finance.

    Examples: AAPL, NVDA, MSFT, GOOGL, AMZN.
    """

    try:
        ticker = yf.Ticker(symbol.upper())

        hist = ticker.history(period="1d")

        if hist.empty:
            return f"Stock '{symbol}' not found."

        price = round(hist["Close"].iloc[-1], 2)

        return f"{symbol.upper()} stock price: ${price} USD"

    except Exception as e:
        return f"Error fetching stock price: {str(e)}"


# =====================================================
# RESOURCE: SUPPORTED ASSETS
# =====================================================

@mcp.resource("market://supported-assets")
def supported_assets() -> str:
    """
    Provides information about supported cryptocurrencies
    and stocks.

    A resource provides data that an MCP client can read.
    """

    return """
SUPPORTED CRYPTOCURRENCIES
==========================

Bitcoin
  CoinGecko ID: bitcoin
  Ticker: BTC

Ethereum
  CoinGecko ID: ethereum
  Ticker: ETH

Solana
  CoinGecko ID: solana
  Ticker: SOL

Cardano
  CoinGecko ID: cardano
  Ticker: ADA

Ripple
  CoinGecko ID: ripple
  Ticker: XRP

Dogecoin
  CoinGecko ID: dogecoin
  Ticker: DOGE


SUPPORTED STOCKS
================

The server uses Yahoo Finance through yfinance.

AAPL  - Apple
MSFT  - Microsoft
NVDA  - NVIDIA
GOOGL - Alphabet
AMZN  - Amazon
META  - Meta
TSLA  - Tesla


AVAILABLE TOOLS
===============

get_crypto_price(crypto)
    Get the current cryptocurrency price.

get_stock_price(symbol)
    Get the latest stock price.
"""


# =====================================================
# PROMPT: MARKET ANALYSIS
# =====================================================

@mcp.prompt(
    name="analyze_market",
    title="Analyze Market",
    description="Generate a market analysis request for a cryptocurrency or stock"
)
def analyze_market(
    symbol: str,
    asset_type: str = "stock"
) -> str:
    """
    Generate a reusable market-analysis prompt.

    This is a PROMPT, not a tool.
    """

    if asset_type.lower() == "crypto":

        return f"""
Analyze the cryptocurrency {symbol}.

Please:

1. Get its current USD price.
2. Identify the cryptocurrency.
3. Explain the current market context.
4. Discuss important factors that could affect its price.
5. Identify key risks.
6. Provide a concise summary.

Use the MCP tool get_crypto_price to retrieve
the current price before performing the analysis.

Do not invent market data.
Clearly distinguish current data from general analysis.
"""

    return f"""
Analyze the stock {symbol}.

Please:

1. Get the latest stock price.
2. Identify the company.
3. Explain the current market context.
4. Discuss important factors affecting the stock.
5. Identify key risks.
6. Provide a concise summary.

Use the MCP tool get_stock_price to retrieve
the latest price before performing the analysis.

Do not invent market data.
Clearly distinguish current data from general analysis.
"""


# =====================================================
# START MCP SERVER
# =====================================================

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000
    )
