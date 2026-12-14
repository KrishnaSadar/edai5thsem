import os
import json
import duckdb
import pandas as pd
try:
    from langchain.agents import AgentExecutor, create_react_agent
except ImportError:
    from langchain.agents.agent import AgentExecutor
    from langchain.agents.react.agent import create_react_agent
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import Tool
from langchain.schema import AgentAction, AgentFinish

# Initialize LLM
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=api_key)
else:
    print("WARNING: GEMINI_API_KEY not set. Agent will fail without it.")
    llm = None

class SQLQueryTool:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.schema = self._get_schema()
    
    def _get_schema(self):
        schema = {"columns": []}
        for col in self.df.columns:
            schema["columns"].append({
                "name": col,
                "dtype": str(self.df[col].dtype)
            })
        return json.dumps(schema)

    def run(self, query: str):
        """
        Generates and executes a DuckDB SQL query based on the natural language query.
        """
        # 1. Generate SQL
        prompt = f"""
        You are an expert DuckDB SQL developer.
        Table name is 'data'.
        Schema: {self.schema}
        
        Convert this question to SQL: "{query}"
        Output ONLY the SQL. No markdown.
        """
        try:
            sql_response = llm.invoke(prompt).content.strip()
            # Clean SQL
            sql = sql_response.replace("```sql", "").replace("```", "").strip()
            
            # 2. Execute SQL
            con = duckdb.connect(database=":memory:")
            con.register("data", self.df)
            result_df = con.execute(sql).fetchdf()
            con.close()
            
            return result_df.to_string()
        except Exception as e:
            return f"Error executing SQL: {e}"

def get_solver_agent(rag_pipeline, df=None, filter_metadata=None):
    tools = []
    
    # RAG Tool
    retriever = rag_pipeline.get_retriever(filter=filter_metadata)
    def retrieve_func(query):
        docs = retriever.get_relevant_documents(query)
        return "\n\n".join([d.page_content for d in docs])
    
    tools.append(Tool(
        name="KnowledgeBase",
        func=retrieve_func,
        description="Useful for answering questions about specific text content, policies, or details in the document. Input should be a specific search query."
    ))

    # SQL Tool (if DF is provided)
    if df is not None:
        sql_tool = SQLQueryTool(df)
        tools.append(Tool(
            name="DataAnalysis",
            func=sql_tool.run,
            description="Useful for aggregating data, counting, summing, or finding averages. Input should be a natural language question like 'What is the total sales?'."
        ))

    # ReAct Prompt
    template = """Answer the following questions as best you can. You have access to the following tools:

{tools}

IMPORTANT: You must answer in the SAME LANGUAGE as the user's question.
If the user asks in Hindi, answer in Hindi. If in Spanish, answer in Spanish.

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question (IN THE SAME LANGUAGE AS THE QUESTION)

Begin!

Question: {input}
Thought:{agent_scratchpad}"""

    prompt = PromptTemplate.from_template(template)
    
    agent = create_react_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
    return agent_executor

def format_response(raw_output: str, query: str):
    """
    Formatter Agent: Structures the output into strict JSON.
    """
    prompt = f"""
    You are a strict JSON formatter.
    
    User Query: {query}
    Raw Answer: {raw_output}
    
    Format the answer into this JSON structure:
    {{
        "Generate_SQL": "The SQL query used (if any), otherwise empty string",
        "Result_in_csv": "The data result in CSV format (if any), otherwise empty string",
        "Key_insight": "A detailed paragraph explaining the answer and insights. MUST BE IN THE SAME LANGUAGE AS THE USER QUERY."
    }}
    
    If the Raw Answer contains data, try to format it as CSV in 'Result_in_csv'.
    If the Raw Answer is just text, put it in 'Key_insight'.
    Output ONLY valid JSON.
    """
    
    response = llm.invoke(prompt).content.strip()
    
    # Clean code blocks
    if response.startswith("```json"):
        response = response[7:]
    if response.endswith("```"):
        response = response[:-3]
        
    return response.strip()
