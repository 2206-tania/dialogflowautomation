from typing import Dict, List, Optional
from google.cloud.dialogflowcx_v3 import types, services
from google.cloud import dialogflowcx_v3beta1
from google.cloud.dialogflowcx_v3beta1 import ResponseMessage
from google.cloud.dialogflowcx_v3beta1 import EventHandler
from google.cloud.dialogflowcx_v3beta1 import Page
from google.cloud.dialogflowcx_v3beta1 import TransitionRoute
from google.cloud.dialogflowcx_v3beta1 import Fulfillment
from  google.protobuf.json_format import MessageToDict

from dialogflow_cx_api.base import InterviewerMain
import copy

class InterviewerPages(InterviewerMain):
    def __init__(self, flow_id:str, **kwargs):
        super().__init__(**kwargs)
        self.flow_id = flow_id
        self.client = dialogflowcx_v3beta1.PagesClient(credentials=self.scoped_credentials, client_options=self.client_options)
        self.parent_value = "projects/" + self.project_id + "/locations/" + self.location_id + "/agents/" + self.agent_id + "/flows/" + self.flow_id
        
        self.page_name_map = {"END_SESSION":self.parent_value+"/pages/"+"END_SESSION" ,"START_PAGE":self.parent_value+"/pages/"+ "START_PAGE"}
        self.page_id_map = {self.parent_value+"/pages/"+"END_SESSION" :"END_SESSION",self.parent_value+"/pages/"+ "START_PAGE":"START_PAGE"}
        
        self.map_pages()
    
    def map_pages(self) -> None:
        """Map Page display name to pade id
        """
        pages = self.list_pages()
        for page in pages:
            self.page_name_map[page.display_name] = page.name
            self.page_id_map[page.name] = page.display_name
        return
    
    def update_page(self, req):
        res = self.client.update_page(req)
        return res
    
    def list_pages(self, page_size:int=1000) -> services.pages.pagers.ListPagesPager:
        request = dialogflowcx_v3beta1.ListPagesRequest(parent=self.parent_value, page_size=page_size)
        response = self.client.list_pages(request=request)
        return response
    
    def get_page(self, page_name: str, return_json: bool = False) -> types.Page:
        # if page_name in self.page_id_map:
        #     page_id = page_name
        if page_name in self.page_name_map:
            page_id = self.page_name_map[page_name]
        else :
            print("None")
            return None
        
        
        request = dialogflowcx_v3beta1.GetPageRequest(name = page_id)
        page = self.client.get_page(request)
        
        return page if not return_json else self.convert_to_json(page)
    
    def add_intent_route(self, page_name:str, intent_name:str, fulfillment: List[Dict],
    target_page_id: Optional[str] = None,
    target_flow_id: Optional[str] = None,
    parameterAction: Optional[List[Dict]] = None) -> types.Page:
        """Add Intent Based route to page

        Args:
            page_name (str): Page ID
            intent_name (str): Name of the intent you want to add
            fulfillment (List[Dict]): Fufilment for the routes
            parameterAction (List[Dict]): parameter presets Optional

        Returns:
            types.Page: [description]
        """
        page = self.get_page(page_name)

        if parameterAction:
            trigger_fulfillment = {'messages': fulfillment, 'set_parameter_actions': parameterAction}
        else:
           trigger_fulfillment = {'messages': fulfillment}

        if target_flow_id:
            route = {'intent': intent_name, 'trigger_fulfillment': trigger_fulfillment, 'target_flow': target_flow_id}
        elif target_page_id:
            route = {'intent': intent_name, 'trigger_fulfillment': trigger_fulfillment, 'target_page': target_page_id}
        else:
            route = {'intent': intent_name, 'trigger_fulfillment': trigger_fulfillment}

        page.transition_routes.append(route)

        req = dialogflowcx_v3beta1.UpdatePageRequest()
        req.page = page

        res = self.client.update_page(req)
        return res

    def list_transition_routes(self, page_name:str):
        page = self.get_page(page_name)
        return page.transition_routes

    
    def update_transistion_fulfilment(self, page_name:str, transition_type:str, fulfillment: List[List[Dict]]) -> types.Page:
        page = self.get_page(page_name)

        if transition_type == 'routes':
            req = page.transition_routes
        elif transition_type == 'route_groups':
            req = page.transition_route_groups
        elif transition_type == 'event_handlers':
            req = page.event_handlers
        else:
            raise NotImplementedError("Update for this type of transistion not implemented")

        for i in range(min(len(req), len(fulfillment))):
            req[i].trigger_fulfillment = {'message': fulfillment[i]}
        
        if transition_type == 'intent':
            page.transition_routes = req
        elif transition_type == 'route_groups':
            page.transition_route_groups = req
        elif transition_type == 'event_handlers':
            page.event_handlers = req
        
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    
    def create_page(self , display_name , description = "" ):
        
        page = dialogflowcx_v3beta1.Page()
        page.display_name = display_name
        page.entry_fulfillment = {}
        page.event_handlers = []
        page.transition_routes = []
        if description.strip() != "":
            page.description = description
        
        request = dialogflowcx_v3beta1.CreatePageRequest()
        request.parent = self.parent_value
        request.page = page
        
        response = self.client.create_page(request=request)
        self.page_name_map[response.display_name] = response.name
        self.page_id_map[response.name]=response.display_name
        return response
    
    def update_entry_fulfilment(self , page_name , dialogue , payload="" ):
        page = self.get_page(page_name)
        if page is None :
            print("Page is None")
            return 
        try:
            fullfillment_arr = []
            if dialogue!="":
                fullfillment_arr.append({"text":{ "text": [dialogue] } })
            if payload!="":
                fullfillment_arr.append(ResponseMessage({"payload": (payload)}))
            page.entry_fulfillment = Fulfillment({"messages":fullfillment_arr})
        except :
            print( "Error")

        req = dialogflowcx_v3beta1.UpdatePageRequest()
        req.page = page
        res =  self.client.update_page(req)
        return res
    def addEventHandler(self, page_name, intent , target_page, dialogue, payload="" ):
        fullfillment_arr = []
        if dialogue and dialogue!="":
            fullfillment_arr.append({"text":{ "text": [dialogue] } })
        if payload!="":
            fullfillment_arr.append(ResponseMessage({"payload": (payload)}))
        fulfillment = Fulfillment({"messages":fullfillment_arr })
        if target_page!= "" and target_page in self.page_name_map:
            target_page_path = self.page_name_map[target_page]
        else :
            target_page_path = ""
        event_handler = EventHandler({"event" : intent , "trigger_fulfillment" : fulfillment , "target_page":target_page_path})
        page = self.get_page(page_name)
        a = True
        new_event_handlers = []
        if page.event_handlers :
            for handler in page.event_handlers :
                if event_handler.event == handler.event:
                    a = False 
                    new_event_handlers.append(event_handler)
                else  :
                    new_event_handlers.append(handler)
                
        if (a):
            new_event_handlers.append(event_handler)
        page.event_handlers = new_event_handlers
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    def add_routes_to_page(self, page_name , intents):
        page = self.get_page(page_name)
        print(page)
        for intent in intents:
            intent["target_page"] = page.name
            page.transition_routes.append(intent)
        print(page)
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
        
    def get_page_by_page_id(self , page_id , return_json: bool = False):
        request = dialogflowcx_v3beta1.GetPageRequest(name = page_id)
        page = self.client.get_page(request)
        
        return page if not return_json else self.convert_to_json(page)
    
    def update_transition_fulfillment(self , page_name , intent_name , dialogue , payload={} , target_page=""):
        page = self.get_page(page_name)
        print(page)
        new_routes = []
        
        route_to_add ={}
        res_msg_text  = ResponseMessage({
                    "text" : ResponseMessage.Text(**{"text" : [dialogue]})
        })
        route_to_add["trigger_fulfillment"] = {"messages": []}
        route_to_add["trigger_fulfillment"]["messages"].append(res_msg_text)
        if isinstance(payload , list):
            for load in payload :
                res_msg_payload = ResponseMessage({"payload":load})
                route_to_add["trigger_fulfillment"]["messages"].append(res_msg_payload)
        else :    
            res_msg_payload = ResponseMessage({"payload":payload})
            route_to_add["trigger_fulfillment"]["messages"].append(res_msg_payload)
        if target_page.strip()!= "":
            target_page_path =self.page_name_map[target_page]
            route_to_add["target_page"] = target_page_path
        route_to_add["intent"] =intent_name
        route_to_add = TransitionRoute(route_to_add)
        a = True
        for route in (page.transition_routes):
            if "intent"  in route and route.intent == intent_name :
                a = False    
                new_routes.append(route_to_add)
            else :
                new_routes.append(route)
        if a :
            new_routes.append(route_to_add)
        page.transition_routes = new_routes
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    
    def update_condition_routing(self , page_name ,condition, target_page , dialogue = "" ,  payload= ""  ):
        page = self.get_page(page_name)
        new_routes = []
        route_to_add ={}
        if target_page.strip()!= "":
            target_page_path =self.page_name_map[target_page]
            route_to_add["target_page"] = target_page_path
        else :
            print("Target Page is Empty")
             
        route_to_add["condition"] =condition
        route_to_add["trigger_fulfillment"] = {"messages":[]}
        if dialogue != "":
            res_msg_text  = ResponseMessage({
                        "text" : ResponseMessage.Text(**{"text" : [dialogue]})
            })
            route_to_add["trigger_fulfillment"]["messages"].append(res_msg_text)
        if payload != "":
            res_msg_payload = ResponseMessage({"payload":payload})
            route_to_add["trigger_fulfillment"]["messages"].append(res_msg_payload)
            
        route_to_add = TransitionRoute(route_to_add)
        a = True
        for route in (page.transition_routes):
            if "condition"  in route and route.condition == condition :
                a = False
                new_routes.append(route_to_add)
            else :
                new_routes.append(route)
        if a :
            new_routes.append(route_to_add)
        page.transition_routes = new_routes
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    def create_duplicate_conditional_routing(self , page_name ,condition,new_condition):
        page = self.get_page(page_name)
        new_routes = []
        a = True
        b = True
        route_to_add = { "condition":new_condition}
        for route in (page.transition_routes):
            
            # print(route)
            # print(route.condition)
            if "condition" in route and route.condition == new_condition:
                b = False
                continue 
            new_routes.append(route)   
            
            if "condition"  in route and route.condition == condition :
                a = False
                # current_condition = {}
                # print(route)
                route_to_add["trigger_fulfillment"] = route.trigger_fulfillment
                route_to_add["target_page"] = route.target_page
                # current_condition = route
                # print(current_condition)

                # for key in route:
                #     current_condition[key] = route[key]
        # print(a, b)        
        if a == False :
            # current_condition.condition = new_condition
            # current_condition.name = new_condition
            # current_condition["triggerFulfillment"] = Fulfillment()
            # route_to_add = current_condition
            route_to_add = TransitionRoute(route_to_add)
            new_routes.append(route_to_add)
            print("hii")
        else:
            print('routing not found')
        page.transition_routes = new_routes
        
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    
    def remove_existing_conditional_routing_of_page(self , page_name    ):
        page = self.get_page(page_name)
        new_routes = []
        page.transition_routes = new_routes
        request = dialogflowcx_v3beta1.UpdatePageRequest(page=page)
        return self.client.update_page(request)
    
    def update_add_dialogue_to_entry_fulfillment(self , page_name , video_dialogue_mapping ):
        page = self.get_page(page_name)
        if page is None :
            return 
        entry_fulfillment = page.entry_fulfillment
        fullfillment_arr = []
        for item in entry_fulfillment.messages :
            item = self.convert_to_json(item)
            if "text" not in item :
                fullfillment_arr.append(ResponseMessage(item))
            if "payload"in item and  "video-name" in item["payload"]:
                video_name = item["payload"]["video-name"]
                if "$session.params.video-name" == video_name:
                    dialogue = "$session.params.dialogue" 
                else :
                    dialogue = video_dialogue_mapping[video_name]["dialogue"]
        fullfillment_arr.append({"text":{ "text": [dialogue] } })
        
        dialogue = ""
        parameters_arr = []
        for item in entry_fulfillment.set_parameter_actions:
            print(type(item))
            if item.parameter != "dialogue":
                parameters_arr.append(item)
            else :
                print("aaaa" , item)
            if item.parameter == "video-name":
                video_name = item.value 
                if video_name == "$session.params.video-name":
                    dialogue = "$session.params.dialogue"
                else :
                    dialogue = video_dialogue_mapping[video_name]["dialogue"]
        if dialogue != "":
            parameters_arr.append(Fulfillment.SetParameterAction({ "parameter":"dialogue","value": dialogue}))
            
        page.entry_fulfillment.messages = fullfillment_arr
        page.entry_fulfillment.set_parameter_actions  = parameters_arr
        print("ppp", page.entry_fulfillment.set_parameter_actions)
        req = dialogflowcx_v3beta1.UpdatePageRequest()
        req.page = page
        res =  self.client.update_page(req)
        return res
        
        
        # print("lennn", len(entry_fulfillment.messages))
        
        # print("ppp",page)
        
        # print( "eeeee",entry_fulfillment)
        # print("ppp", page)
        # if page is None :
        #     print("Page is None")
        #     return 
        # try:
        #     fullfillment_arr = []
        #     if dialogue!="":
        #         fullfillment_arr.append({"text":{ "text": [dialogue] } })
        #     if payload!="":
        #         fullfillment_arr.append(ResponseMessage({"payload": (payload)}))
        #     page.entry_fulfillment = Fulfillment({"messages":fullfillment_arr})
        # except :
        #     print( "Error")

        # req = dialogflowcx_v3beta1.UpdatePageRequest()
        # req.page = page
        # res =  self.client.update_page(req)
        # return res
        
        
        
        
        
        
                
        
        
        
        
