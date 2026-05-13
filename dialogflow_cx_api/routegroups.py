from typing import Dict, List, Optional
from google.cloud.dialogflowcx_v3 import types, services
from google.cloud import dialogflowcx_v3

from dialogflow_cx_api.base import InterviewerMain

class InterviewerRouteGroups(InterviewerMain):
    def __init__(self, flow_id:str, **kwargs):
        super().__init__(**kwargs)
        self.flow_id = flow_id
        self.client = dialogflowcx_v3.TransitionRouteGroupsClient(credentials=self.scoped_credentials, client_options=self.client_options)
        self.parent_value = "projects/" + self.project_id + "/locations/" + self.location_id + "/agents/" + self.agent_id + "/flows/" + self.flow_id
        self.route_group_map = {}
    
    def map_route_groups(self):
        """Map Page display name to pade id
        """
        route_groups = self.list_route_groups()
        for route_grp in route_groups:
            self.route_group_map[route_grp.display_name] = route_grp.name
    
    def list_route_groups(self, page_size: int = 1000) -> services.pages.pagers.ListPagesPager:
        request = dialogflowcx_v3.ListTransitionRouteGroupsRequest(parent=self.parent_value, page_size=page_size)
        response = self.client.list_transition_route_groups(request=request)
        return response

    def get_route_group(self, group_id: str):
        req = dialogflowcx_v3.GetTransitionRouteGroupRequest(name=group_id)
        return self.client.get_transition_route_group(request=req)
    
    def add_route(self, group_name:str, intent_name:str, fulfillment: List[Dict], parameterAction: Optional[List[Dict]] = None):
        group = self.get_route_group(group_name)

        if parameterAction:
            trigger_fulfillment = {'messages': fulfillment, 'set_parameter_actions': parameterAction}
        else:
           trigger_fulfillment = {'messages': fulfillment}
        

        route = {'intent': intent_name, 'trigger_fulfillment': trigger_fulfillment}

        group.transition_routes.append(route)
        req = dialogflowcx_v3.UpdateTransitionRouteGroupRequest()
        req.transition_route_group = group

        return self.client.update_transition_route_group(request=req) 
    
