from typing import Any, Dict, List
from google.cloud.dialogflowcx_v3 import types, services
from google.cloud import dialogflowcx_v3

from dialogflow_cx_api.base import InterviewerMain


class InterviewerEntity(InterviewerMain):
    def __init__(self, cred_path:str, project_id:str, agent_id: str, location_id: str):
        super().__init__(cred_path, project_id, agent_id, location_id)
        
        self.client = dialogflowcx_v3.EntityTypesClient(credentials=self.scoped_credentials, client_options=self.client_options)
        self.map_entity_id = {}
        self.map_entities()
    
    def map_entities(self):
        """Mapping entites display name with id"""
        entities = self.list_entities()
        for entity in entities:
            self.map_entity_id[entity.display_name] = entity.name
        return
    
    def list_entities(self, page_size:int=1000) -> services.entity_types.pagers.ListEntityTypesPager:
        request = dialogflowcx_v3.ListEntityTypesRequest()
        request.parent = self.parent_value
        request.page_size = page_size

        response = self.client.list_entity_types(request=request)
        return response

    def create_entity(self, entity_json:List[Dict], display_name:str, kind: str = "KIND_MAP") -> types.EntityType:
        entity_type = dialogflowcx_v3.EntityType()
        entity_type.kind = kind
        entity_type.display_name = display_name
        entity_type.entities = entity_json

        request = dialogflowcx_v3.CreateEntityTypeRequest(parent=self.parent_value, entity_type=entity_type)

        response = self.client.create_entity_type(request=request)
        
        return response
    
    def get_entity(self, entity_id: str) -> types.EntityType:
        request = dialogflowcx_v3.GetEntityTypeRequest(name=entity_id)
        return self.client.get_entity_type(request)
    
    def update_entity(self, entity_id: str, update: dict):
        entity = self.get_entity(entity_id)

        if 'entities' in update.keys() and not update['all']:
            entity.entities.extend(update['entities'])
        elif update['all']:
            entity.entities = update['entities']
        
        entity.display_name = update['display_name'] if 'display_name' in update.keys() else entity.display_name

        if 'all' in update.keys():
            del update['all']
        
        update_req = dialogflowcx_v3.UpdateEntityTypeRequest()
        update_req.entity_type = entity
        update_req.update_mask = {'paths': list(update.keys())}

        response = self.client.update_entity_type(request=update_req)

        return response


        
    

