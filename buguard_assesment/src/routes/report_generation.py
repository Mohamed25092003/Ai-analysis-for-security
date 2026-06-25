from email.mime import audio
from fastapi import APIRouter ,UploadFile, File
from fastapi.responses import JSONResponse ,StreamingResponse
import json
from controllers.PreprocessingController import PreprocessingController
from controllers.EnrichController import EnrichController
from controllers.RiskController import RiskController
from controllers.ReportController import ReportController
from models.schemas.ReportSchema import ReportSchema


preprocessing_controller = PreprocessingController()

report_generation = APIRouter(
    tags=["Dark_Atlas_Assesment_report_generation"]
)


@report_generation.post("/report_generation")
async def report_generation_endpoint():

    assets = ReportController().load_assets()
    risk_calculation_Ai = RiskController().ai_score_unstructured(assets=assets)
    risk_calculation_rule_based = RiskController().rule_based_score(assets=assets)
    if risk_calculation_Ai is None:
        return JSONResponse(content={"error": "Failed to retrieve AI risk calculation."}, status_code=500)
    if risk_calculation_rule_based is None:
        return JSONResponse(content={"error": "Failed to retrieve rule-based risk calculation."}, status_code=500)  
    total_score = RiskController().total_score(risk_calculation_Ai, risk_calculation_rule_based)
    if total_score is None:
        return JSONResponse(content={"error": "Failed to calculate total risk score."}, status_code=500)
    report_schema = ReportController().create_schema(ReportSchema)
    report= ReportController().generate_report(assets=assets, risk_score=total_score, schema=report_schema)
    if report is None:
        return JSONResponse(content={"error": "Failed to generate report."}, status_code=500)
    return JSONResponse(content={"report": report}, status_code=200)

    


    
    
    



    
    

    

  

    