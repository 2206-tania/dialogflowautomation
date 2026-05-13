
from google.cloud import dialogflowcx_v3beta1
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from google.cloud.dialogflowcx_v3beta1 import Agent


class InterviewerAgent():
    def __init__(self, cred_path: str, project_id: str,location_id: str,):
        print(cred_path, project_id,  location_id)
        self.cred_path =  cred_path
        self.project_id = project_id
        self.location_id = location_id
        self.client_options = {}
        if location_id != "global":
            api_endpoint = f"{location_id}-dialogflow.googleapis.com:443"
            self.client_options["api_endpoint"] = api_endpoint

        self.parent_value = "projects/" + self.project_id + "/locations/" + self.location_id 
        
        self.credentials = service_account.Credentials.from_service_account_file(cred_path)
        self.scoped_credentials = self.credentials.with_scopes(['https://www.googleapis.com/auth/cloud-platform'])
        self.authed_session = AuthorizedSession(self.scoped_credentials)
        
        self.client = dialogflowcx_v3beta1.AgentsClient(credentials=self.scoped_credentials, client_options=self.client_options)

        
    def create_agent(self , display_name , time_zone, default_language_code ="en")->Agent:
        agent = dialogflowcx_v3beta1.Agent()
        agent.display_name = display_name
        agent.time_zone = time_zone
        agent.default_language_code = default_language_code
        request = dialogflowcx_v3beta1.CreateAgentRequest()
        request.parent = self.parent_value
        request.agent = agent
        response = self.client.create_agent(request=request)
        return response
        
    # def delete_agent():
        
        