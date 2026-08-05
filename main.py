import os

import certifi
import requests
import streamlit as st

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain.tools import tool






from langchain.agents import create_react_agent, AgentExecutor
# ==========================================
# LOAD ENV VARIABLES
# ==========================================

os.environ["SSL_CERT_FILE"]= certifi.where()
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")


# ==========================================
# STREAMLIT PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="AI Research & Weather Agent",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "An AI agent powered by OpenAI, Tavily Search, and Weatherstack. "
            "It can answer general questions, search the web, and check current weather."
        )
    },
)
st.title("🤖 Agentic AI Assistant")

# ==========================================
# CUSTOM STYLING
# ==========================================
st.markdown(
    """
    <style>
        .block-container {
            max-width: 900px;
            padding-top: 2rem;
            padding-bottom: 5rem;
        }

        .app-subtitle {
            color: #6b7280;
            font-size: 1rem;
            margin-top: -0.75rem;
            margin-bottom: 1.5rem;
        }

        .status-card {
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            margin-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@tool
def get_weather(city: str) -> str:
    """Fetch Weather information for the city"""
    print(f"Getting weather for {city}...")

    url = (
        f"https://api.weatherstack.com/current?"
        f"access_key={WEATHER_API_KEY}&query={city}"
    )

    response = requests.get(url)
    data = response.json()

    if "current" not in data:
        return "Weather data not available."

    return (
        f"The current temperature in {city} is {data['current']['temperature']}°C "
        f"with {data['current']['weather_descriptions'][0]}."
    )

#print(get_weather("New Delhi"))


search_tool = TavilySearchResults(max_results = 2)

'''result = search_tool.invoke("what is the Capital of india?")
print(f"Results: \n{result} ")'''

llm = ChatOpenAI(
    model = "gpt-3.5-turbo",
    temperature = 0,
)
'''response = llm.invoke(f"what is the Capital of india?")
response

    
print(response)'''
# ==========================================
# PROMPT
# ==========================================

prompt = hub.pull("hwchase17/react")

#prompt

# ==========================================
# TOOLS
# ==========================================
tools = [search_tool, get_weather]
# ==========================================
# CREATE AGENT
# ==========================================

agent = create_react_agent(
    llm = llm,
    tools = tools,
    prompt = prompt
)
# ==========================================
# EXECUTOR
# ==========================================

agent_executer = AgentExecutor(
    agent = agent,
    tools = tools,
    verbose = True, #Whatever agent executes/ logs you will be able to see in terminal
    handle_parsing_errors=True
)
#==========================================
#RUN
#=========================================

'''response = agent_executer.invoke(
    {"input": 
        (
        "What is the capital of India and what is the weather in India?"
        )
    }
)
print(response["output"])


response = agent_executer.invoke(
    {"input": 
        (
        "Tell me latest news about CJP"
        )
    }
)
print(response["output"])'''

# ==========================================
# UI INPUT
# ==========================================

user_query = st.text_input(
    "Enter your query:",
    placeholder="Example: Find the capital of India and current weather"
)

# ==========================================
# RUN AGENT
# ==========================================

if st.button("Run Agent"):

    if user_query:

        with st.spinner("Agent is thinking..."):

            try:
                response = agent_executer.invoke({
                    "input": user_query
                })

                st.success("Response Generated")

                st.markdown("## Final Response")
                st.write(response["output"])

            except Exception as e:
                st.error(f"Error: {str(e)}")

    else:
        st.warning("Please enter a query")
