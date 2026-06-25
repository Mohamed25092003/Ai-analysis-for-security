import httpx

from helpers.Config import get_settings, settings

from helpers.Database import SessionLocal
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from models.enums.ModelParam import ModelParam




class BaseController():
    def __init__(self):
        self.settings = get_settings()
        self.groq_api_key = self.settings.GROQ_API_KEY
        self.llm = ChatGroq(
                    model="llama-3.3-70b-versatile",
                    temperature=ModelParam.temperature.value,
                    api_key=self.groq_api_key
                            )
        self.db = SessionLocal()

       