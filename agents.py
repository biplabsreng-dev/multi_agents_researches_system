from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Model factory
# ---------------------------------------------------------------------------
# `get_llm` lets the Streamlit UI (or any other caller) choose the model and
# temperature at runtime instead of being locked to one global instance.
def get_llm(model: str = "gpt-4o-mini", temperature: float = 0.0) -> ChatOpenAI:
    return ChatOpenAI(model=model, temperature=temperature)


# A default instance is kept around so writer_chain / critic_chain below
# (and any code that still imports the old module-level `llm`) keep working.
llm = get_llm()


# ---------------------------------------------------------------------------
# Agents
# ---------------------------------------------------------------------------
def build_search_agent(model_llm=None):
    return create_agent(
        model=model_llm or llm,
        tools=[web_search],
    )


def build_reader_agent(model_llm=None):
    return create_agent(
        model=model_llm or llm,
        tools=[scrape_url],
    )


# ---------------------------------------------------------------------------
# Writer chain
# ---------------------------------------------------------------------------
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.
     Topic: {topic}

     Research Gathered:
     {research}

     Structure the report as:
     - Introduction
     - Key Findings (minimum 3 well-explained points)
     - Conclusion
     - Sources (list all URLs found in the research)

     Be detailed, factual and professional.
     """),
])


def build_writer_chain(model_llm=None):
    return writer_prompt | (model_llm or llm) | StrOutputParser()


writer_chain = build_writer_chain()


# ---------------------------------------------------------------------------
# Critic chain
# ---------------------------------------------------------------------------
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

     Report:
     {report}

     Respond in this exact format:

     Score: x/10

     Strengths:
     - ...
     - ...

     Areas to Improve:
     - ...
     - ...

     One line verdict:
     ..."""),
])


def build_critic_chain(model_llm=None):
    return critic_prompt | (model_llm or llm) | StrOutputParser()


critic_chain = build_critic_chain()
