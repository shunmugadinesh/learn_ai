import os

from crewai import Task

from app.agents import issue_investigator, log_analyzer, sre_solution_specialist

# Create output directory for task results
os.makedirs("task_outputs", exist_ok=True)

# Task 1: Analyze log file to identify issues - by passing user input via custom tool 'log_provider' (Recommended)
analyze_logs_task = Task(
    description="""Analyze error log:
    your analysis should Identify: 
    1. Use the 'log_provider' tool to retrieve the full log content.
    2. ERROR/CRITICAL messages
    3. root cause
    4. issue classification:
        - Infra (issue like EMR , spark nodel loss/termination issue, airflow api issue, access issue, network issue, resource issue, throttling issue)
        - Development (issues like code, sql, data, configuration)
    Focus on finding the primary issue that needs to be resolved    
    - create final answer in text with proper format.""",
    expected_output=""" A detailed analysis report containing points:
        issue classification, primary description (max 2 lines), key errors, root cause.        
    Otherwise,""",
    agent=log_analyzer,
    # output_file="task_outputs/log_analysis.md",
)

# Task 1: Analyze log file to identify issues - by passing user input directly in description
# For local testing using main()
read_analyze_logs_task = Task(
    description="""Read and Analyze log file: {log_file_path}
    your analysis should Identify: 
    1. Read the file in given path, for any read error or file not found issue raise exception
    2. ERROR/CRITICAL messages
    3. root cause
    4. issue classification:
        - Infra (issue like EMR , spark nodel loss/termination issue, airflow api issue, access issue, network issue, resource issue, throttling issue)
        - Development (issues like code, sql, data, configuration)
    Focus on finding the primary issue that needs to be resolved    
    - create final answer in text with proper format.""",
    expected_output=""" A detailed analysis report containing points:
        issue classification, primary description (max 2 lines), key errors, root cause.
        - If the log file not found or cannot be read, reply "unable to read log" and stop further execution
    Otherwise,""",
    agent=log_analyzer,
    output_file="task_outputs/log_analysis.md",
)

# Task 2: Investigate
investigate_issue_task = Task(
    description="""Find solutions for the identified issue: similar errors, documentation, community fixes.""",
    expected_output="""Investigation findings: similar issues, official docs, solutions, best practices.""",
    agent=issue_investigator,
    context=[analyze_logs_task],
    output_file="task_outputs/investigation_report.md",
)

# Task 3: Provide actionable solution
sre_action_task = Task(
    description="""Provide remediation plan:
    SRE role is provided in agent backstory, so provide solution based on that.
    **Development Issues:** RCA, fix details, escalation to Dev team
    **Infra Issues:** If just rerun is enough due to interminate issue (Airflow/EMR/Spark/throttling), provide rerun steps with monitoring. If not, escalate with logs.""",
    expected_output="""A minimal investigation report including only below points:
        - issue title,issue Classification, Root cause, 
        - Can SRE fix the issue? Yes/No only
            - if yes means, provide SRE actions with commands to rerun and monitor.
            - if no / in case of same failure after rerun, cascade to Dev team by giving RCA and exact error log.        
        - Keep it short for that SRE can easily understand what they need to do as next steps and execute it
        - Dont provide any extra information other than above points
        - create final answer in text with proper format.""",
    agent=sre_solution_specialist,
    context=[analyze_logs_task],
    output_file="task_outputs/solution_plan.md",
)
