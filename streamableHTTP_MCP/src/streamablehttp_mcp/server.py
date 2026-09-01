
# ---------------------------------------------------------
# IMPORTS
# ---------------------------------------------------------

# os is used to read environment variables.
# We will use it to get the GNews API key from .env
import os

# httpx is an HTTP client for Python.
# We use it to make HTTP requests to the GNews API.
import httpx

# load_dotenv() loads variables from the .env file
# into the application's environment.
from dotenv import load_dotenv

# FastMCP makes it easy to create an MCP server
# and expose Python functions as MCP tools.
from fastmcp import FastMCP


# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------

# Load variables from the .env file.
#
# Example .env:
#
# GNEWS_API_KEY=xxxxxxxxxxxxxxxx
#
load_dotenv()


# Read the GNews API key from the environment.
GNEWS_API_KEY = os.getenv("GNEWS_API_KEY")


# Make sure the API key exists before starting the server.
#
# Without an API key, we cannot call the GNews API.
if not GNEWS_API_KEY:
    raise RuntimeError("GNEWS_API_KEY is not configured")


# ---------------------------------------------------------
# CREATE MCP SERVER
# ---------------------------------------------------------

# Create our MCP server.
#
# "GNews News Server" is the name of our MCP server.
#
# Cursor will connect to this MCP server and discover
# the tools that we expose from it.
mcp = FastMCP("GNews News Server")


# ---------------------------------------------------------
# MCP TOOL: search_news
# ---------------------------------------------------------

# @mcp.tool tells FastMCP:
#
# "Expose the following Python function as an MCP tool."
#
# This means Cursor/LLM will be able to discover and call:
#
#     search_news(...)
#
@mcp.tool
async def search_news(
    query: str,
    language: str = "en",
    country: str | None = None,
    max_results: int = 10,
    sort_by: str = "publishedAt",
) -> dict:
    """
    Search news articles using the GNews API.

    This function becomes an MCP tool.

    Cursor can call this tool when the user asks something like:

        "Search for the latest news about OpenAI"

    Cursor may generate a tool call similar to:

        search_news(
            query="OpenAI",
            language="en",
            max_results=10,
            sort_by="publishedAt"
        )

    Args:
        query:
            The topic or keywords to search for.

            Examples:
                "OpenAI"
                "Artificial Intelligence"
                "Model Context Protocol"

        language:
            Language of the news articles.

            Example:
                "en" = English

        country:
            Optional country filter.

            Examples:
                "us" = United States
                "in" = India

        max_results:
            Number of articles to return.

            Allowed range:
                1 - 100

        sort_by:
            How GNews should sort the results.

            "publishedAt"
                Newest articles first.

            "relevance"
                Most relevant articles first.

    Returns:
        A dictionary containing the search query,
        total number of articles and article information.
    """


    # -----------------------------------------------------
    # INPUT VALIDATION
    # -----------------------------------------------------

    # Make sure the user actually provided a search query.
    #
    # .strip() removes spaces from the beginning/end.
    #
    # Example:
    #
    # query = "   "
    #
    # This should not be sent to GNews.
    if not query.strip():
        raise ValueError("query cannot be empty")


    # Make sure max_results is within the allowed range.
    #
    # Example:
    #
    # 0   -> invalid
    # 10  -> valid
    # 100 -> valid
    # 101 -> invalid
    if not 1 <= max_results <= 100:
        raise ValueError("max_results must be between 1 and 100")


    # Make sure sort_by contains a supported value.
    #
    # We only allow:
    #
    #     publishedAt
    #     relevance
    #
    if sort_by not in {"publishedAt", "relevance"}:
        raise ValueError(
            "sort_by must be either 'publishedAt' or 'relevance'"
        )


    # -----------------------------------------------------
    # PREPARE GNEWS API REQUEST
    # -----------------------------------------------------

    # These are the query parameters that will be sent
    # to the GNews API.
    #
    # The final HTTP request will look conceptually like:
    #
    # https://gnews.io/api/v4/search?
    #     q=OpenAI
    #     &lang=en
    #     &max=10
    #     &sortby=publishedAt
    #     &apikey=XXXXXXXX
    #
    params = {
        # The topic/keywords that we want to search for.
        "q": query,

        # Language of the news articles.
        "lang": language,

        # Maximum number of articles to return.
        "max": max_results,

        # Sorting method.
        "sortby": sort_by,

        # GNews authentication.
        #
        # The API key comes from the .env file.
        "apikey": GNEWS_API_KEY,
    }


    # If a country was provided, add it to the request.
    #
    # Example:
    #
    # country="in"
    #
    # becomes:
    #
    # "country": "in"
    #
    if country:
        params["country"] = country


    # GNews Search API endpoint.
    #
    # This is the external API that our MCP server
    # communicates with.
    url = "https://gnews.io/api/v4/search"


    # -----------------------------------------------------
    # CALL GNEWS API
    # -----------------------------------------------------

    # Create an asynchronous HTTP client.
    #
    # AsyncClient allows us to make the HTTP request
    # asynchronously without blocking the application.
    #
    # timeout=30 means:
    #
    # "Don't wait more than 30 seconds for GNews."
    async with httpx.AsyncClient(timeout=30.0) as client:

        # Send a GET request to GNews.
        #
        # params=params automatically converts our dictionary
        # into URL query parameters.
        response = await client.get(
            url,
            params=params
        )


    # -----------------------------------------------------
    # HANDLE GNEWS API ERRORS
    # -----------------------------------------------------

    # HTTP status code 200 means the request succeeded.
    #
    # Anything else means something went wrong.
    #
    # Examples:
    #
    # 401 -> invalid API key
    # 403 -> access denied
    # 429 -> rate limit exceeded
    # 500 -> GNews/server error
    #
    if response.status_code != 200:
        raise RuntimeError(
            f"GNews API error {response.status_code}: "
            f"{response.text}"
        )


    # -----------------------------------------------------
    # CONVERT GNEWS RESPONSE TO PYTHON DICTIONARY
    # -----------------------------------------------------

    # GNews returns JSON.
    #
    # response.json() converts that JSON into
    # a Python dictionary.
    data = response.json()


    # Create an empty list where we will store
    # the articles in a clean format.
    articles = []


    # GNews returns articles inside:
    #
    # {
    #     "articles": [...]
    # }
    #
    # We loop through each article.
    for article in data.get("articles", []):

        # Create our own simplified article object.
        #
        # Instead of returning the entire GNews response,
        # we return only the fields that are useful to the LLM.
        articles.append(
            {
                # Article headline.
                "title": article.get("title"),

                # Short article description.
                "description": article.get("description"),

                # Article content, if provided by GNews.
                "content": article.get("content"),

                # URL where the article can be opened.
                "url": article.get("url"),

                # Article image URL.
                "image": article.get("image"),

                # Publication date/time.
                "published_at": article.get("publishedAt"),

                # Information about the news source.
                "source": {
                    "name": article.get("source", {}).get("name"),
                    "url": article.get("source", {}).get("url"),
                },
            }
        )


    # -----------------------------------------------------
    # RETURN RESULT TO MCP CLIENT
    # -----------------------------------------------------

    # This dictionary becomes the result of the MCP tool.
    #
    # The flow is:
    #
    # Cursor
    #    ↓
    # MCP tool call
    #    ↓
    # search_news()
    #    ↓
    # GNews API
    #    ↓
    # articles
    #    ↓
    # return this dictionary
    #    ↓
    # Cursor
    #
    return {
        # The query that was searched.
        "query": query,

        # Total number of matching articles reported by GNews.
        "total_articles": data.get("totalArticles", 0),

        # Our cleaned list of articles.
        "articles": articles,
    }


# ---------------------------------------------------------
# START MCP SERVER
# ---------------------------------------------------------

# This condition checks whether this Python file
# is being executed directly.
#
# Example:
#
#     python server.py
#
# or:
#
#     uv run server.py
#
# If this file is imported by another Python file,
# the MCP server will not automatically start.
if __name__ == "__main__":

    # Start the MCP server.
    #
    # FastMCP handles the MCP communication layer.
    #
    # Cursor connects to this server and can discover
    # the search_news tool.
    mcp.run("streamable-http")
