from fastapi import HTTPException, status, APIRouter

from services.cloud_sql_service import DatabaseAutomationService

router = APIRouter(prefix="/cloud-sql", 
                   tags=["Cloud SQL"],
                   responses={})

@router.post("/start")
async def start_cloud_sql_instance():
    projects = ['academia-321314'] 

    try:
        for project in projects:
            result = await DatabaseAutomationService().list_instances(project_id=project, action='start')
        return result
    
    except HTTPException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{e}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno do servidor: {e}"
        )
    

@router.post("/stop")
async def stop_cloud_sql_instance():
    projects = ['academia-321314'] 

    try:
        for project in projects:
            result = await DatabaseAutomationService().list_instances(project_id=project, action='stop')
        return result
    
    except HTTPException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{e}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno do servidor: {e}"
        )
    

# [M.4MIqD6\/OCdI7
# sFa}jjL.]=FR.,0g