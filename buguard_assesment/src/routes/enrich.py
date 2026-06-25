
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from controllers.EnrichController import EnrichController

enrich = APIRouter(tags=["Dark_Atlas_Assessment_Enrich"])


@enrich.post("/enrich")
async def enrich_assets():
    controller = EnrichController()

    assets = controller.load_assets()
    if not assets:
        return JSONResponse(
            content={"error": "No assets found in DB."},
            status_code=400
        )

    
    enriched = controller.get_enriched_data(assets)
    if not enriched:
        return JSONResponse(
            content={"error": "Failed to enrich data."},
            status_code=500
        )
    
    update_result = controller.update_assets(enriched)

    return JSONResponse(
        content={
            "total": len(enriched),
            "updated_in_db": update_result["updated"],
            "enriched_data": enriched
        },
        status_code=200
    )
