from typing import Dict, List
from google.cloud.dialogflowcx_v3 import types, services
from google.cloud import dialogflowcx_v3

from dialogflow_cx_api.base import InterviewerMain

class InterviewerIntents(InterviewerMain):
    def __init__(self, cred_path:str, project_id:str, agent_id: str, location_id: str):
        """Interviewer Intent Object used to deal with intents (CRUD)

        Args:
            cred_path (str): path to credentials.json
            project_id (str): You can get project id from Dialogflow
            agent_id (str): [description]
            location_id (str): [description]
        """
        super().__init__(cred_path, project_id, agent_id, location_id)
        
        self.client = dialogflowcx_v3.IntentsClient(credentials=self.scoped_credentials,client_options=self.client_options)
        
        self.intent_name_map = {}
        self.intent_id_map = {}
        self.map_intents()
    
    def map_intents(self) -> None:
        """Mapping intents display name with id"""
        intents = self.list_intents()
        for intent in intents:
            self.intent_name_map[intent.display_name] = intent.name
            self.intent_id_map[intent.name] = intent.display_name
        return
    
    def list_intents(self, page_size:int=1000) -> services.intents.pagers.ListIntentsPager:
        """List all the intents in Dialogflow

        Args:
            page_size (int, optional): max number intents to get. Defaults to 1000.

        Returns:
            services.intents.pagers.ListIntentsPager: List of Intents
        """

        request = dialogflowcx_v3.ListIntentsRequest(parent=self.parent_value, page_size=page_size)

        response = self.client.list_intents(request=request)
        return response

    def create_intents(self, display_name:str, description:str, training_phrases:List[Dict]) -> types.Intent:
        """Creates an Intent

        Args:
            display_name (str): Name of your intent
            description (str): Short discription of intent
            training_phrases (List[Dict]): List of training phrases

        Returns:
            types.Intent: Intent which is just created
        """
        intent = dialogflowcx_v3.Intent()
        intent.description = description
        intent.display_name = display_name
        intent.training_phrases = training_phrases

        request = dialogflowcx_v3.CreateIntentRequest(parent=self.parent_value, intent=intent)
        
        response = self.client.create_intent(request=request)
        self.intent_name_map[response.display_name] = response.name
        self.intent_id_map[response.name] = response.display_name
        return response

    def get_intent(self, intent_id:str) -> types.Intent:
        """Get a perticular intent by intent id

        Args:
            intent_id (str): intent id

        Returns:
            types.Intent: Intent
        """
        request = dialogflowcx_v3.GetIntentRequest(name=intent_id)
        response = self.client.get_intent(request=request)
        return response
    
    def update_intent(self, intent_id:str, update:Dict) -> types.Intent:
        """Update an intent

        Args:
            intent_id (str): Intent ID
            update (Dict): An dict containing what want to update and the update

        Returns:
            types.Intent: Updated Intent
        """
        intent = self.get_intent(intent_id)

        if 'training_phrases' in update.keys() and not update['all']:
            intent.training_phrases.extend(update['training_phrases'])
        elif update['all']:
            intent.training_phrases = update['training_phrases']
        
        intent.display_name = update['display_name'] if 'display_name' in update.keys() else intent.display_name

        if 'all' in update.keys():
            del update['all']
        
        update_req = dialogflowcx_v3.UpdateIntentRequest()
        update_req.intent = intent
        update_req.update_mask = {'paths': list(update.keys())}

        response = self.client.update_intent(request=update_req)

        return response
    
    # def get_intent_name_by_display_name(self , display_name):
    #     return self.intent_name_map[display_name]