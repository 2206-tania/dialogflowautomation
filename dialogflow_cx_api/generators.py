from google.cloud.dialogflowcx_v3beta1 import GeneratorsAsyncClient, GeneratorsClient, ListGeneratorsRequest, Generator, CreateGeneratorRequest, GetGeneratorRequest
from dialogflow_cx_api.base import InterviewerMain


class InterviewerGenerators(InterviewerMain):
    def __init__(self, cred_path:str, project_id:str, agent_id: str, location_id: str):
        """Interviewer Intent Object used to deal with intents (CRUD)

        Args:
            cred_path (str): path to credentials.json
            project_id (str): You can get project id from Dialogflow
            agent_id (str): [description]
            location_id (str): [description]
        """
        super().__init__(cred_path, project_id, agent_id, location_id)
        
        self.client = GeneratorsClient(credentials=self.scoped_credentials,client_options=self.client_options)
        self.client_async = GeneratorsAsyncClient(credentials=self.scoped_credentials,client_options=self.client_options)
        
        self.generator_name_map = {}
        self.map_generators()
    
    
    def map_generators(self):
        """Mapping generators display name with id"""
        
        generators = self.list_generators()
        for generator in generators:
            self.generator_name_map[generator.display_name] = generator.name
        return
    
    def list_generators(self, page_size:int=1000):
        """List all the Generators in Dialogflow

        Args:
            page_size (int, optional): max number intents to get. Defaults to 1000.

        Returns:
            List of Generators
        """

        request = ListGeneratorsRequest(parent=self.parent_value, page_size=page_size)

        response = self.client.list_generators(request=request)
        return response
    
    def create_generator(self, display_name: str, prompt: str, model: str):
        generator = Generator()
        generator.display_name = display_name
        generator.prompt_text.text = prompt
        generator.llm_model_settings.model = model
        
        request = CreateGeneratorRequest(
            parent=self.parent_value,
            generator=generator,
        )
        
        response = self.client.create_generator(request)
        
        return response
    
    def get_generator(self, generator_id: str):
        request = GetGeneratorRequest(name=generator_id)
        
        response = self.client.get_generator(request)
        
        return response
    
    
    def update_generator(self, generator_id:str, update:dict):
        """Update an generator

        Args:
            generator_id (str): Generator ID
            update (Dict): An dict containing what want to update and the update

        Returns:
            types.Intent: Updated Intent
        """
        generator = self.get_generator(generator_id)
        
        raise NotImplementedError
        
        