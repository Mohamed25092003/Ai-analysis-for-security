from fastapi import APIRouter
from fastapi.responses import JSONResponse
from controllers.AgentController import AgentController
import asyncio
from models.schemas.AgentRequest import AgentRequest

agent_router = APIRouter(tags=["Dark_Atlas_Agent"])

@agent_router.post("/agent")
async def agent_endpoint(agent_request: AgentRequest):
    query = agent_request.query
    assets = agent_request.assets

    if not query:
        return JSONResponse(content={"error": "Query is required."}, status_code=400)
    try:
        import asyncio
        controller = AgentController()
        result = await asyncio.wait_for(
            asyncio.to_thread(controller.run, query, assets ),
            timeout=120.0
        )
        return JSONResponse(content=result, status_code=200)
    except asyncio.TimeoutError:
        return JSONResponse(content={"error": "Agent timed out."}, status_code=504)
    except Exception as e:
        return JSONResponse(content={"error": f"Agent failed: {str(e)}"}, status_code=500)