from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
from google.protobuf.json_format import MessageToDict

# projects/shl-interviewer-370706/locations/asia-south1/agents/9ad4d296-1e28-496d-9608-10c3a10925f0/environments/4663a5ea-297f-4512-ae3a-7aeb61fd009d

class InterviewerMain(object):
    def __init__(self, cred_path:str, project_id:str, agent_id: str, location_id: str, environment: str = None):
        self.project_id = project_id
        self.location_id = location_id
        self.agent_id = agent_id
        self.environment = environment

        # print(project_id, location_id, agent_id)
        # raise KeyboardInterrupt("Test")

        self.client_options = {}
        if location_id != "global":
            api_endpoint = f"{location_id}-dialogflow.googleapis.com:443"
            self.client_options["api_endpoint"] = api_endpoint

        self.parent_value = "projects/" + self.project_id + "/locations/" + self.location_id + "/agents/" + self.agent_id

        if self.environment and len(self.environment) <= 2:
            self.parent_value += f"/environments/{self.environment}"
        
        self.credentials = service_account.Credentials.from_service_account_file(cred_path)
        self.scoped_credentials = self.credentials.with_scopes(['https://www.googleapis.com/auth/cloud-platform'])
        self.authed_session = AuthorizedSession(self.scoped_credentials)
    
    def convert_to_json(self, res):
        if hasattr(res, '__getitem__'):
            return MessageToDict(res[0]._pb)
        else:
            return MessageToDict(res._pb)


        