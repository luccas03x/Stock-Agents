#IMPORT DAS LIBS
import os
from datetime import datetime

import yfinance as yf
from ddgs import DDGS

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


# CRIANDO YAHOO FINANCE TOOL
def fetch_stock_price(ticket):
    stock = yf.Ticker(ticket).history(period="1y")
    if stock.empty:
        return f"No price data found for {ticket} on Yahoo Finance. Check if the ticket is correct."

    # Fechamento de cada semana do último ano (cerca de 52 linhas), para o
    # agente enxergar o ano inteiro e não só o começo e o fim da tabela
    weekly = stock["Close"].resample("W").last().round(2)
    weekly.index = weekly.index.strftime("%Y-%m-%d")

    first, last = stock["Close"].iloc[0], stock["Close"].iloc[-1]
    summary = (
        f"Stock: {ticket}\n"
        f"Period: {stock.index[0]:%Y-%m-%d} to {stock.index[-1]:%Y-%m-%d}\n"
        f"First close: {first:.2f} | Last close: {last:.2f} | Change: {(last / first - 1) * 100:.2f}%\n"
        f"Lowest close: {stock['Close'].min():.2f} | Highest close: {stock['Close'].max():.2f}\n\n"
        "Weekly closing prices:\n"
    )
    return summary + weekly.to_string()


@tool("Yahoo Finance Tool")
def yahoo_finance_tool(ticket: str) -> str:
    """Fetches stocks prices for {ticket} from the last year about a specific company from Yahoo Finance API"""
    try:
        return fetch_stock_price(ticket.strip().upper())
    except Exception as error:
        return f"Could not fetch the price of {ticket}: {error}"


# IMPORTANDO OPENAI LLM - GPT
def get_api_key():
    # No Streamlit Cloud a chave fica nos Secrets; rodando no computador, no .env
    try:
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


api_key = get_api_key()
if not api_key:
    st.error("OPENAI_API_KEY not found. Add it to the .env file or to the Streamlit secrets.")
    st.stop()

os.environ['OPENAI_API_KEY'] = api_key
llm = LLM(model=os.getenv("OPENAI_MODEL_NAME", "gpt-5.4-mini"))


stockPriceAnalyst = Agent(
    role= "Senior stock price Analyst",
    goal="Find the {ticket} stock price and analyses trends",
    backstory="""You're highly experienced in analyzing the price of an specific stock
    and make predictions about its future price.""",
    verbose=True,
    llm= llm,
    max_iter= 5,
    tools=[yahoo_finance_tool],
    allow_delegation=False
)


getStockPrice = Task(
    description= "Analyze the stock {ticket} price history and create a trend analyses of up, down or sideways",
    expected_output = """Specify the current trend stock price - up, down or sideways.
    eg. stock= 'AAPL, price UP'
""",
    agent= stockPriceAnalyst
)


# IMPORTANDO A TOOL DE SEARCH
@tool("DuckDuckGo News Search")
def search_tool(query: str) -> str:
    """Searches the latest news about a stock or company on DuckDuckGo News. Use one search for each stock."""
    try:
        news = DDGS().news(query, max_results=10)
    except Exception as error:
        return f"Could not search the news about {query}: {error}"

    if not news:
        return f"No news found for {query}."

    return "\n\n".join(
        f"Title: {item.get('title')}\n"
        f"Date: {item.get('date')}\n"
        f"Source: {item.get('source')}\n"
        f"Snippet: {item.get('body')}\n"
        f"Link: {item.get('url')}"
        for item in news
    )


newsAnalyst = Agent(
    role= "Stock News Analyst",
    goal="""Create a short summary of the market news related to the stock {ticket} company. Specify the current trend - up, down or sideways with
    the news context. For each request stock asset, specify a numbet between 0 and 100, where 0 is extreme fear and 100 is extreme greed.""",
    backstory="""You're highly experienced in analyzing the market trends and news and have tracked assest for more then 10 years.

    You're also master level analyts in the tradicional markets and have deep understanding of human psychology.

    You understand news, theirs tittles and information, but you look at those with a health dose of skepticism.
    You consider also the source of the news articles.
    """,
    verbose=True,
    llm= llm,
    max_iter= 10,
    tools=[search_tool],
    allow_delegation=False
)


get_news = Task(
    description= f"""Take the stock {{ticket}} and always include BTC to it (if not request).
    Use the search tool to search each one individually.

    The current date is {datetime.now():%Y-%m-%d}.

    Compose the results into a helpfull report""",
    expected_output = """A summary of the overall market and one sentence summary for each request asset.
    Include a fear/greed score for each asset based on the news. Use format:
    <STOCK ASSET>
    <SUMMARY BASED ON NEWS>
    <TREND PREDICTION>
    <FEAR/GREED SCORE>
""",
    agent= newsAnalyst
)


stockAnalystWrite = Agent(
    role = "Senior Stock Analyts Writer",
    goal= """Analyze the trends price and news and write an insighfull compelling and informative 3 paragraph long newsletter based on the stock report and price trend. """,
    backstory= """You're widely accepted as the best stock analyst in the market. You understand complex concepts and create compelling stories
    and narratives that resonate with wider audiences.

    You understand macro factors and combine multiple theories - eg. cycle theory and fundamental analyses.
    You're able to hold multiple opinions when analyzing anything.
""",
    verbose = True,
    llm=llm,
    max_iter = 5,
    allow_delegation = True
)


writeAnalyses = Task(
    description = """Use the stock price trend and the stock news report to create an analyses and write the newsletter about the {ticket} company
    that is brief and highlights the most important points.
    Focus on the stock price trend, news and fear/greed score. What are the near future considerations?
    Include the previous analyses of stock trend and news summary.
""",
    expected_output= """An eloquent 3 paragraphs newsletter formated as markdown in an easy readable manner. It should contain:

    - 3 bullets executive summary
    - Introduction - set the overall picture and spike up the interest
    - main part provides the meat of the analysis including the news summary and fead/greed scores
    - summary - key facts and concrete future trend prediction - up, down or sideways.
""",
    agent = stockAnalystWrite,
    context = [getStockPrice, get_news]
)


crew = Crew(
    agents = [stockPriceAnalyst, newsAnalyst, stockAnalystWrite],
    tasks = [getStockPrice, get_news, writeAnalyses],
    verbose = True,
    process= Process.hierarchical,
    share_crew=False,
    manager_llm=llm,
)


# results= crew.kickoff(inputs={'ticket': 'AAPL'})

with st.sidebar:
    st.header('Enter the Stock to Research')

    with st.form(key='research_form'):
        topic = st.text_input("Select the ticket")
        submit_button = st.form_submit_button(label = "Run Research")

if submit_button:
    topic = topic.strip().upper()

    if not topic:
        st.error("Please fill the ticket field")
    else:
        try:
            results = crew.kickoff(inputs={'ticket': topic})
        except Exception as error:
            st.error(f"The research failed: {error}")
        else:
            st.subheader("Results of your research:")
            st.write(results.raw)
