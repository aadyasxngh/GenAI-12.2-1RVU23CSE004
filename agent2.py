import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash-latest",
    temperature=0.3,
    google_api_key=os.getenv("GEMINI_API_KEY")
)

def get_currency_and_market_info(country, currency, exchange_rates, indices_data):
    prompt = f"""
You are a financial data assistant. Given the following real-time data for {country}, 
provide a clean, structured summary.

Country: {country}
Official Currency: {currency}

Exchange Rates (1 unit of {currency}):
{exchange_rates}

Stock Market Indices:
{indices_data}

Provide:
1. A brief introduction about {country}'s economy and currency.
2. A clear table of exchange rates.
3. A summary of each stock index and what it represents.
4. Any notable trends or facts about these markets.

Keep it concise and informative.
"""
    try:
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return f"Error generating summary: {str(e)}"