from mcp.server.fastmcp import FastMCP
import httpx
from bs4 import BeautifulSoup
import os

# ------------------ Server Config ------------------
PORT = int(os.environ.get("PORT", 10000))
print(f"[CONFIG] Server will run on port {PORT}")

mcp = FastMCP("DuckDuckGo MCP Server", host="0.0.0.0", port=PORT)
print("[INIT] MCP server initialized")

# ------------------ DuckDuckGo Search Tool ------------------
@mcp.tool()
def duckduckgo_search(query: str, max_results: int = 5) -> str:
    """
    Search DuckDuckGo for a query and return top results.
    """
    print(f"[TOOL] DuckDuckGo search called with query='{query}', max_results={max_results}")

    try:
        url = "https://duckduckgo.com/html/"
        params = {"q": query}
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

        print(f"[REQUEST] Sending request to {url} with params={params}")
        r = httpx.get(url, params=params, headers=headers, timeout=10)
        print(f"[RESPONSE] Status code: {r.status_code}")

        if r.status_code != 200:
            print("[ERROR] DuckDuckGo request failed")
            return f"❌ DuckDuckGo request failed with status code {r.status_code}"

        print("[PARSING] Parsing HTML response with BeautifulSoup")
        soup = BeautifulSoup(r.text, "html.parser")
        results = []

        print("[RESULTS] Extracting search results")
        for a in soup.select(".result__a", limit=max_results):
            title = a.get_text(strip=True)
            href = a.get('href')
            results.append(f"• {title} - {href}")
            print(f"[RESULT] {title} -> {href}")

        if not results:
            print("[WARNING] No results found")
            return "⚠️ No results found."

        print(f"[SUCCESS] Returning {len(results)} results")
        return "\n".join(results)

    except Exception as e:
        print(f"[EXCEPTION] {str(e)}")
        return f"❌ DuckDuckGo search failed: {str(e)}"

# ------------------ Run MCP Server ------------------
if __name__ == "__main__":
    print(f"🚀 DuckDuckGo MCP Server running on port {PORT}")
    mcp.run()
