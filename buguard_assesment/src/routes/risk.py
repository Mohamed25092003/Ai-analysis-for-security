from email.mime import audio
from fastapi import APIRouter ,UploadFile, File
from fastapi.responses import JSONResponse ,StreamingResponse
import json
from helpers.Config import get_settings
from controllers.RiskController import RiskController



risk = APIRouter(
    tags=["Dark_Atlas_Assesment_RISK"]
)


@risk.post("/risk")
async def risk_assessment(
    assets: list[dict] = None,
):
 
    risk_calculation_Ai = RiskController().ai_score_unstructured(assets=assets)
    risk_calculation_rule_based = RiskController().rule_based_score(assets=assets)
    if risk_calculation_Ai is None:
        return JSONResponse(content={"error": "Failed to retrieve AI risk calculation."}, status_code=500)
    if risk_calculation_rule_based is None:
        return JSONResponse(content={"error": "Failed to retrieve rule-based risk calculation."}, status_code=500)  
    total_score = RiskController().total_score(risk_calculation_Ai, risk_calculation_rule_based)
    if total_score is None:
        return JSONResponse(content={"error": "Failed to calculate total risk score."}, status_code=500)
    return JSONResponse(content={"score": total_score}, status_code=200)


    
    

    

  

    