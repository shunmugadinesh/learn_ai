import os

from crewai import Crew, Process 
from crewai.tools import tool
from app.tasks import (analyze_logs_task, investigate_issue_task,
                   sre_action_task)
# from tasks_2 import (analyze_logs_task, investigate_issue_task,
#                    sre_action_task)

from app.agents import issue_investigator, log_analyzer, sre_solution_specialist

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
# Go up 2 levels to project root (from v1/ -> intermediate/ -> agents/)
project_root = (os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))).replace("\\", "/")  # Normalize path for cross-platform compatibility


# Enhanced DevOps crew with advanced configuration
devops_crew = Crew(
    agents=[log_analyzer],
    tasks=[analyze_logs_task],
    verbose=False,
    process=Process.sequential,
    cache=True,
    max_rpm=30,
    raise_on_failure=True,  # ← Add this line
)

devops_crew2 = Crew(
    agents=[sre_solution_specialist],
    tasks=[sre_action_task],
    verbose=False,
    process=Process.sequential,
    cache=True,
    max_rpm=30,
    raise_on_failure=True,  # ← Add this line
)

def run_crew_task(crew, inputs, task_name):
    """Helper function to run a crew task."""
    print(f"\n🚀 Starting {task_name}...")
    result = crew.kickoff(inputs=inputs)
    print(f"✅ Completed {task_name}")
    return result

def run_sre_analysis(prompt: str):
    
    # 1. Define the tool INSIDE this function so it can 'see' huge_log_string
    @tool("log_provider")
    def log_provider_tool() -> str:
        """Returns the full content of the log for analysis."""
        return prompt
    
    # 2. Assign the dynamic tool to your agent temporarily
    # This ensures the agent uses the tool for THIS specific request
    log_analyzer.tools = [log_provider_tool]

    print("\n🚀 Starting Enhanced SRE Issue Analysis...")  
          
    read_file = run_crew_task(devops_crew, inputs={"input": prompt}, task_name="read log file and analyze")        
    
    needles = ["unable to read", "could not be found","file read failure","no data could be read"]
    if any(needle in read_file for needle in needles):
        raise Exception(" Log file could not be read. Stopping further execution.")            
    final_result = run_crew_task(devops_crew2, inputs={}, task_name="SRE action task to provide solution plan")

    print("\n🎉 SRE analysis completed!")
    return final_result

if __name__ == "__main__":
    try:
        print("\n🚀 Starting Enhanced SRE Issue Analysis...")

        # Scenario 1: Columnnot found error in Spark query logs
         
        log_file = (script_dir + "/dummy_logs/spark_error_column.log").replace("\\", "/")
        log_file="C:\D-Drive\GitHub\learn_ai\issue_anlyser\dummy_logs\spark_memory.log"
        print(log_file)
        log_file="""
2026-05-01 22:28:14,215 INFO org.apache.spark.sql.SparkSession - Running SQL query
2026-05-01 22:28:14,987 ERROR org.apache.spark.sql.execution.QueryExecution - Query failed
org.apache.spark.sql.AnalysisException: cannot resolve customer_age' given input columns: [customer_id, customer_name, order_date, order_amount];
at org.apache.spark.sql.catalyst.analysis.package$AnalysisErrorAt.failAnalysis(package.scala:42)
at org.apache.spark.sql.catalyst.analysis.Analyzer$ResolveReferences.resolveColumn(Analyzer.scala:123)
at org.apache.spark.sql.catalyst.analysis.Analyzer$ResolveReferences.apply(Analyzer.scala:90)
2026-05-01 22:28:15,001 WARN org.apache.spark.scheduler.TaskSetManager - Lost task 0.0 in stage 2 (TID 5) due to unresolved column error
2026-05-01 22:28:15,002 INFO org.apache.spark.scheduler.DAGScheduler - Job aborted due to stage failure
2026-05-01 22:28:15,003 ERROR org.apache.spark.SparkContext - Spark job failed: SQL query references non-existent column 'customer_age'
"""
        # result = devops_crew.kickoff(inputs={"log_file_path": os.path.join(project_root, "agents/dummy_logs/database_connection_error.log")})
        read_file = run_crew_task(devops_crew, inputs={"error_log": log_file}, task_name="read log file and analyze")        
      
        needles = ["unable to read", "could not be found","file read failure","no data could be read"]
        if any(needle in read_file for needle in needles):
            raise Exception(" Log file could not be read. Stopping further execution.")            
        # print(read_file)
        run_crew_task(devops_crew2, inputs={}, task_name="SRE action task to provide solution plan")

        print("\n🎉 SRE analysis completed!")
    except Exception as e:
        print(f"❌ An error occurred during the analysis: {e}")
