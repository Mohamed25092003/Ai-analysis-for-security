from fastapi import APIRouter ,UploadFile, File
from fastapi.responses import JSONResponse ,StreamingResponse
import json
from helpers.Config import get_settings
from models.schemas.QuerySchema import QuerySchema
from controllers.QueryController import QueryController


query = APIRouter(
    tags=["Dark_Atlas_Assesment_QUERY"]
)


@query.get("/query")
async def query_assets(
    query: str = None,
):
    if not query:
        return JSONResponse(content={"error": "Query parameter is required."}, status_code=400)
    schema=QueryController().create_schema(QuerySchema)
    structured_data = QueryController().get_structured_data(query, schema)
    if structured_data:
       filtered_data = QueryController().search_assets(structured_data)
       return JSONResponse(content={"filtered_data": filtered_data}, status_code=200)
    
    else:
        return JSONResponse(content={"error": "Failed to retrieve structured data."}, status_code=500)

    

    


    
    

    

  

    