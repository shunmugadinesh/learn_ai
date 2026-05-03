from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from app.main import devops_crew, devops_crew2, run_sre_analysis
# from main import run_my_agents 

app = FastAPI()

class ChatRequest(BaseModel):
    model: str
    messages: list


# Add this new route above or below your chat_completions route
@app.get("/v1/models")
async def list_models():
    """
    Tells Open WebUI what models/agents are available.
    """
    return {
        "object": "list",
        "data": [
            {
                "id": "sre-issue-analyser",  # This name will show in Open WebUI
                "object": "model",
                "created": 1677610602,
                "owned_by": "crewai"
            }
        ]
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    # Extract the user's last message
    # user_prompt = request.messages[-1]["content"]
    last_msg = request.messages[-1]
    # SAFELY extract the prompt regardless of format
    if isinstance(last_msg, dict):
        user_prompt = last_msg.get("content", "")
    else:
        user_prompt = str(last_msg)

    print(f"\n🚀New request received with model: {request.model}")
    print(f"📥 Received prompt: {user_prompt}")
    
    # RUN YOUR AGENTS HERE
    try:
        # 2. Run Crew 1: Log Analysis
        # analysis_result = devops_crew.kickoff(inputs={"error_log": user_prompt})
        
        # # 3. Run Crew 2: SRE Solution
        # final_solution = devops_crew2.kickoff(inputs={}) #"analysis": str(analysis_result)
        
        final_solution = run_sre_analysis(user_prompt)

        # 4. Return the result in OpenAI format
        return {
            "id": "crew-123",
            "object": "chat.completion",
            "model": request.model,
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": str(final_solution)
                },
                "finish_reason": "stop"
            }]
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8001,reload=True)