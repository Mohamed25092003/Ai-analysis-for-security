from email.mime import audio
from fastapi import APIRouter ,UploadFile, File
from fastapi.responses import JSONResponse ,StreamingResponse
import json
from controllers.PreprocessingController import PreprocessingController

preprocessing_controller = PreprocessingController()

bugaurd_import = APIRouter(
    tags=["Dark_Atlas_Assesment"]
)

@bugaurd_import.post("/import")
async def import_assets(
    file: UploadFile = File(...)
):
    if not (preprocessing_controller.check_file_extension(file.filename)):
        return JSONResponse(content={"error": "Invalid file type. Please upload a valid JSON file."}, status_code=400)
    content = await file.read()

    data = json.loads(content)

    validated_data = preprocessing_controller.preprocess_data(data)

    vaidate_ip = preprocessing_controller.validate_ip(validated_data)

    duplicate_data, unique_data = preprocessing_controller.check_duplicate(vaidate_ip)
    merged_data = preprocessing_controller.merge_duplicates(unique_data, duplicate_data)

    store_data = preprocessing_controller.store_data(merged_data)
    return JSONResponse(content={
        "validated_data": len(validated_data),
        "validated_ip": len(vaidate_ip),
        "duplicate_data": len(duplicate_data),
        "unique_data": len(unique_data),
        "merged_data": len(merged_data),
        "created": store_data["created"],
        "updated": store_data["updated"],
        "data": merged_data
    }, status_code=200)

    
    

    

  

    