try:
    from langchain.agents.agent_executor import AgentExecutor
    print("AgentExecutor found in langchain.agents.agent_executor")
except ImportError:
    print("Not found in langchain.agents.agent_executor")

try:
    from langchain.agents import AgentExecutor
    print("AgentExecutor found in langchain.agents")
except ImportError:
    print("Not found in langchain.agents")
