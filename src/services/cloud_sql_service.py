import asyncio
from google.auth import default
from datetime import datetime, timezone
from googleapiclient.discovery import build
from google.api_core.exceptions import NotFound


class DatabaseAutomationService:
    def __init__(self): 
        credentials, _ = default()
        self.sql_client = build('sqladmin', 'v1beta4', credentials=credentials)

    async def _manage_single_instance(self, project_id: str, instance_name: str, action: str):
        """
        Método auxiliar para iniciar ou parar uma única instância.
        """
        status = await self._check_instance_status(project_id, instance_name)
        
        if status == 'ATUALIZANDO':
            raise Exception(f"Instância '{instance_name}' está em processo de atualização e não pode ser modificada.")
        
        try:
            body = {
                'settings': {
                    'activationPolicy': 'ALWAYS' if action == 'start' else 'NEVER'
                }
            }
            request = self.sql_client.instances().patch(
                project=project_id,
                instance=instance_name,
                body=body
            )
            return request.execute()
        
        except Exception as e:
            raise Exception(f'Erro ao gerenciar a instancia {instance_name}: {e}')

    async def list_instances(self, project_id: str, action: str) -> dict:
        if action not in ['start', 'stop']:
            raise ValueError("Ação inválida. Use 'start' ou 'stop'.")
        
        start_time = datetime.now(timezone.utc)

        try:
            databases = self.sql_client.instances().list(project=project_id).execute()

            desired_state = 'ALWAYS' if action == 'start' else 'NEVER'

            database_tasks = [self._manage_single_instance(project_id, database['name'], action)
                              for database in databases.get('items', [])
                              if database['settings']['activationPolicy'] != desired_state]
            database_results = await asyncio.gather(*database_tasks, return_exceptions=True)
            
            successful_results = [result for result in database_results if not isinstance(result, Exception)]
            failed_results = [result for result in database_results if isinstance(result, Exception)]
            
            end_time = datetime.now(timezone.utc)

            return {
                'success': successful_results,
                'errors': [str(fail) for fail in failed_results],
                'start': start_time.isoformat(),
                'finish': end_time.isoformat(),
                'execution_duration': f'{(end_time - start_time).total_seconds()} seconds'
            }
                        
        except Exception as e:
            raise e
    
    async def _check_instance_status(self, project_id: str, instance_name: str) -> str:
        try:
            request = self.sql_client.instances().get(project=project_id, instance=instance_name)
            instance = request.execute()

            # O estado da instância está no campo 'state'
            state = instance.get('state', '').upper()

            if state == 'RUNNABLE':
                return 'DISPONÍVEL'
            elif state in ['PENDING_CREATE', 'MAINTENANCE', 'REPAIRING', 'SUSPENDING', 'MAINTENANCE']:
                return 'ATUALIZANDO'
            else:
                return 'INDISPONÍVEL'

        except NotFound:
            return 'NÃO ENCONTRADA'
        except Exception:
            return 'ERRO'