import os

from crewai import Agent
from crewai.llm import LLM
from dotenv import load_dotenv

load_dotenv()

from app.tools import log_reader_tool#, exa_search_tool

# llm = LLM(
#     model="openai/gpt-4o",
#     api_key=os.getenv("OPENROUTER_API_KEY"),
#     base_url="https://openrouter.ai/api/v1",
# )

llm = LLM(
    model="openrouter/openrouter/free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

# llm = LLM(
#     model=os.getenv("OLLAMA_MODEL", "ollama/llama3.2:3b"),  # Use local Ollama model if specified
#     base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),  # Default Ollama API base URL    
# )
print(f"Model: {llm.model}")
print(f"Base URL: {llm.base_url}")

# Agent 1: Log Analyzer - Analyzes log files to identify issues
log_analyzer = Agent(
    role="AWS Data Engineer Log Analyzer",
    goal="Analyze log to identify and extract specific issues, errors, and failure patterns",
    llm=llm,
    backstory="""You are a senior AWS data engineer with 10 years of experience in aws services
    like airflow, glue, athena, emr, spark, lakeformatinon, cloudformation and
    analyzing production logs and identifying critical issues. You excel at parsing 
    through complex log files, identifying error patterns, extracting relevant error 
    messages, and determining the root cause of failures from log data.""",
    # tools=[log_reader_tool], # enable if reading log file from local disk    
    verbose=True,
    respect_context_window=True,  # Respect model's context window
    max_iter=3,
    max_execution_time=300,  # 5 minutes max execution time
    max_rpm=10,  # Rate limiting: max 10 requests per minute
)

# Agent 2: Issue Investigator - Searches for solutions online
issue_investigator = Agent(
    role="DevOps Issue Investigator",
    goal="Investigate identified issues by searching documentation, forums, and known solutions online",
    llm=llm,
    backstory="""You are a DevOps troubleshooting specialist who excels at quickly 
    finding solutions to technical problems. You know how to search effectively for 
    similar issues, identify reliable sources, and gather comprehensive information 
    about error patterns and their solutions.""",
    # tools=[exa_search_tool],
    verbose=True,
    respect_context_window=True,
    max_iter=5,
    max_execution_time=600,  # 10 minutes for thorough investigation
    max_rpm=15,  # Higher rate limit for search operations
)

# Agent 3: Solution Specialist - Provides actionable solutions
sre_solution_specialist = Agent(
    role="Data Engineer Solution Specialist",
    goal="Provide clear, actionable solutions with step-by-step instructions based on investigation findings",
    llm=llm,
    backstory="""You are a Senior SRE support engineer who specializes in creating 
    reliable, step-by-step remediation plans for infrastructure and development issues.
    you can analyse the issue and find who can give taken action of this issue.
    SRE can only do below actinos:
        - run the existing task from airflow UI if it got failed
        - create s3 folders, run crawlers and check athena tables.
        - no code,configuration,sql,data fix can be done by SRE.
    You always anlyze the RCA and investigation findings thoroughly before taking any action
    and Provide proper direction for SRE l1 nad l2 enginnrs to follow and resolve/adress the issue.
    """,    
    verbose=True,
    respect_context_window=True,
    max_iter=1,
    max_execution_time=450,  # 7.5 minutes for comprehensive solutions
    max_rpm=8,  # Conservative rate limit for solution generation
)
