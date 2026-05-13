from typing import Dict, List
from google.cloud.dialogflowcx_v3 import types, services
from google.cloud import dialogflowcx_v3

from dialogflow_cx_api.base import InterviewerMain


class InterviewerFlows(InterviewerMain):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client = dialogflowcx_v3.FlowsClient(credentials=self.scoped_credentials, client_options=self.client_options)
    
    def list_flows(self, page_size:int=1000) -> services.pages.pagers.ListPagesPager:
        request = dialogflowcx_v3.ListFlowsRequest(parent=self.parent_value, page_size=page_size)
        response = self.client.list_flows(request=request)
        return response
    