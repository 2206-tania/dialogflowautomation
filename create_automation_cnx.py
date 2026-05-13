import pandas as pd
import json
import json
import math
from ast import literal_eval
from dialogflow_cx_api.intent import InterviewerIntents
from dialogflow_cx_api.pages import InterviewerPages
import time
from dialogflow_cx_api.agent import InterviewerAgent

class DialogflowAutomation:
    def __init__(self, credential_path, project_id, location, excel_path,sheet_name, video_id_mapping_path , intents_json_path  ):
        """
        takes 
        credential path of dialogfow ,
        project of dialogflow agent, 
        location for dialflow agent,
        excel path - path of template excel ,
        sheet_name - sheet_name for excel we needs to use for creating agent 
        video_id_mapping_path - path of video_dialogue_map
        intent_json_path - path of training_phrases json
        
        and it will create agent corresponding template excel 
        """
        self.credential_path = credential_path
        self.project_id = project_id
        self.location = location
        self.flow_id = "00000000-0000-0000-0000-000000000000"
        self.agent_id = ""
        self.excel_path = excel_path
        self.sheet_name = sheet_name
        self.excel_data = pd.read_excel(self.excel_path, sheet_name=self.sheet_name)
        self.video_id_mapping_path = video_id_mapping_path
        self.video_id_mapping = open(self.video_id_mapping_path)
        time.sleep(1)
        self.video_id_mapping = json.load(self.video_id_mapping)
        self.intents_json_path = intents_json_path
        
        self.target_page_payload_mapping = {}
        self.current_page_payload_mapping = {}
        
    # generate payload for adding to entry fulfillment of pages 
    def create_agent(self , display_name , time_zone ="America/New_York" , default_language_code="en"):
        """
        input : credential_path as string  , and
                config_path as path of a json file which contain location, project_id 
        output : agent_id as string 
        """

        agents = InterviewerAgent(cred_path=self.credential_path,project_id= self.project_id,location_id=self.location)
        res = agents.create_agent(display_name , time_zone , default_language_code)
        print("agent_id",res.name.split("/agents/")[1])
        self.agent_id = res.name.split("/agents/")[1]
        return res.name.split("/agents/")[1]
    
    def create_intent_using_training_phrases (self, credential_path, agent_id, project_id, location, display_name, training_phrases ):
        training_phrases_obj= []
        for item in training_phrases:
            training_phrases_obj.append( {
                        "parts": [
                            {
                                "text": item
                            }
                        ],
                        "repeat_count": 1
                    })
        res = self.intents.create_intents(display_name= display_name,training_phrases= training_phrases_obj, description="" )
        return res

    def create_intents(self):
        ''' takes credential_path of dialogflow credentials json, agent_id, project_id, location, excel_path , sheet_name, intents_json_path
            and creates intents listed in the sheet
        '''
        
        f = open(self.intents_json_path)
        intents_repo = json.load(f)
        if "sysRepeatRepeatation" not in self.intents.intent_name_map:
            display_name ="sysRepeatRepeatation"
            intent_data = intents_repo["sysRepeatRepeatation"]
            self.intents.create_intents(display_name= display_name,training_phrases= intent_data["training_phrases"], description="" )
            
        error_training_phrases = []
        for index,  row in self.excel_data.iterrows() :
            item = row
            if item["Type"] != "Intent Trigger":
                continue
            intent = item["Intent"]
            intent_name_map = self.intents.intent_name_map
            if intent not in intent_name_map:
                if intent.strip() not in intents_repo:
                    print("Intent training phrases not available for intent: ", intent)
                    error_training_phrases.append(intent)
                    continue
                intent_data = intents_repo[intent]
                self.intents.create_intents(display_name= intent,training_phrases= intent_data["training_phrases"], description="" )
        print(error_training_phrases)

    
    def generate_payload (self , index ,section_id , page_name ,question_id ,target_page ):
        '''
        takes loaded excel data frames , index of the row , section_id , page_name , question_id
        and it will return payload added to the dialogflow page entry fulfillment
        '''
        options_arr = ["If_incomprehensible","If_ask_to_repeat", "If_ask_question", "If_ambiguous"]
        payload = {}
        if target_page == "END_SESSION":
            payload["endSession"] = "True"
        if math.isnan(question_id):
            video_name = str(section_id)+"_"+page_name + "_fulfillment"
        else :
            video_name = str(section_id)+"_"+page_name + "_fulfillment_"+str(int(question_id))
            
        if "freeSpeechQuestion" in page_name or "situationalQuestion" in page_name :
            payload["turn_switch_timeout"] = 2.5
            payload["initial_user_silence_timeout"] =8
        else :
            payload["turn_switch_timeout"] = 2.5
            payload["initial_user_silence_timeout"] =8
            
        if isinstance(self.excel_data.iloc[index]["SIA Dialogues"], str ):
            payload["video-name"]=video_name  
            payload["video_id"]= str(self.video_id_mapping[video_name]["video_id"])
        if page_name in self.target_page_payload_mapping:
            for item in self.target_page_payload_mapping[page_name]:
                payload[item] = self.target_page_payload_mapping[page_name][item]
        
        target_page_payload = {}
        section_id = int(self.excel_data.iloc[index]["Section ID"])
        page_name = self.excel_data.iloc[index]["Page Name"]
        if  isinstance(self.excel_data.iloc[index]["Insights"] , str ):
            target_page_payload[self.excel_data.iloc[index]["Insights"]] =1
        
            
        # target_page_payload["turn_switch_timeout"] = 1
        # target_page_payload["initial_user_silence_timeout"] = 8
        for item in options_arr:
            if isinstance(self.excel_data.iloc[index][item+"_filler"] , str ):
                target_page_payload[item] ={"video-name":[],"video_id":[]}
                target_page_payload[item]["turn_switch_timeout"] = 2.5
                target_page_payload[item]["initial_user_silence_timeout"] = 8
                video_name = str(section_id)+"_"+page_name + "_"+item+"_filler"
                target_page_payload[item]["video-name"].append(video_name) 
                target_page_payload[item]["video_id"].append(str(self.video_id_mapping[video_name]["video_id"]))
        if isinstance(target_page,str) :
            self.target_page_payload_mapping[target_page]= target_page_payload
        else :
            for target_page_item in target_page :
                self.target_page_payload_mapping[target_page_item] = target_page_payload
        self.current_page_payload_mapping[page_name] = target_page_payload
        if len(payload.keys()) == 0:
            return ""
        return payload
            
    # Create Pages 
    def create_pages(self):
        """
        Create pages at dialogflow
        """
        for index,  row in self.excel_data.iterrows() :
            if isinstance(row["Page Name"], str ):
                page_name = str(row["Page Name"])
            else :
                print("page_name_empty")
                continue
            if page_name not in self.pages.page_name_map :
                print("not_existing_page", page_name)
                self.pages.create_page(display_name=page_name)  


    def update_pages(self):
        
        for index,  row in self.excel_data.iterrows() :
            #  Extracting values from the excel : dialogue , section_id , question_id , target_page
            if isinstance(row["Page Name"], str ):
                page_name = str(row["Page Name"])
            else :
                print( "Page name noneeee",index)
                continue
            print("pageeeee" , page_name)
            
            if isinstance(row["SIA Dialogues"], str ):
                dialogue = str(row["SIA Dialogues"])
            else :
                dialogue = ""
            if isinstance(row["Target Page"], str ) :
                if "[" in row["Target Page"]:
                    target_page = literal_eval(row["Target Page"])
                else :
                    target_page = str(row["Target Page"])
                    if target_page.lower() == "end session":
                        target_page ="END_SESSION"
            else :
                target_page = ""
            if isinstance(row["Section ID"], str ) or isinstance(row["Section ID"], int ):
                section_id = str(row["Section ID"])
            else :
                section_id = "1"
            question_id = (row["Question ID"])
            
            # add entry fullfillment
            if row["Type"] == "Fulfilment" or row["Type"] == "Question" :
                payload = self.generate_payload(index=index, section_id=section_id,page_name=page_name,question_id=question_id, target_page=target_page)
                self.pages.update_entry_fulfilment(page_name=page_name, dialogue=dialogue , payload =payload)
            # Adding conditional routing
            if row["Type"] == "Fulfilment":
                if isinstance(target_page,str) :
                    self.pages.remove_existing_conditional_routing_of_page(page_name)
                    self.pages.update_condition_routing(page_name=page_name, condition="true", target_page=target_page , dialogue ="" )
                else :
                    self.pages.remove_existing_conditional_routing_of_page(page_name)
                    length = len(target_page)
                    first_prob = 1.0/length
                    for i in range(length-1):
                        condition_string ="$sys.func.RAND() <= " + str(round(((i+1)*first_prob),2))
                        self.pages.update_condition_routing(page_name=page_name, condition=condition_string, target_page=target_page[i] , dialogue = "")
                    self.pages.update_condition_routing(page_name=page_name, condition="true", target_page=target_page[length-1] , dialogue  = "")
                
            if row["Type"] == "Extras":
                intent = row["Intent"]
                condition_string = "$session.params.candidate-question != yes AND $session.params.candidate-question != no"
                video_name  = str(section_id)+"_"+page_name + "_"+intent
                if video_name not in ["2_referralName_agencyReferral","2_referralName_employeeReferral"]:
                    payload = {"video-name":video_name , "video_id":str(self.video_id_mapping[video_name]["video_id"]) }
                self.pages.update_condition_routing(page_name=page_name, condition=condition_string, target_page=target_page, dialogue  = dialogue , payload = payload )
                continue
            # Adding routing 
            if row["Type"] == "Intent Trigger":
                intent = row["Intent"]
                video_name  = str(section_id)+"_"+page_name + "_"+intent
                if video_name not in ["2_referralName_agencyReferral","2_referralName_employeeReferral"]:
                    payload = {"video-name":video_name , "video_id":str(self.video_id_mapping[video_name]["video_id"]), "initial_user_silence_timeout":8,"turn_switch_timeout":2.5}
                intent_path = self.intents.intent_name_map[intent]
                if target_page.lower == "end session":
                    target_page ="END_SESSION"
                
                self.pages.update_transition_fulfillment(page_name=page_name, intent_name=intent_path, dialogue=dialogue, payload=payload, target_page =target_page)
                if page_name in self.current_page_payload_mapping :
                    self.target_page_payload_mapping[target_page] = self.current_page_payload_mapping[page_name]
                continue
            
            # Adding sysRepeatRepeatation intent in not mapper pages
            if row["Type"] == "Question":
                video_name  = "repeat_filler"
                payload = []
                payload.append({"video-name": video_name, "video_id":str(self.video_id_mapping[video_name]["video_id"])})
                if math.isnan(question_id):
                    video_name = str(section_id)+"_"+page_name + "_fulfillment"
                else :
                    video_name = str(section_id)+"_"+page_name + "_fulfillment_"+str(int(question_id))
                payload.append({"video-name": video_name, "video_id":str(self.video_id_mapping[video_name]["video_id"])})
                intent_path = self.intents.intent_name_map["sysRepeatRepeatation"] 
                self.pages.update_transition_fulfillment(page_name=page_name, intent_name=intent_path, dialogue= dialogue, payload=payload, target_page ="")
            # Payload for sys.no-match-default
                self.pages.addEventHandler(page_name=page_name, intent = "sys.no-match-default", target_page=target_page, dialogue = "" )
                
            if row["Type"] == "Event Handler":
                intent = row["Intent"]
                video_name  = str(section_id)+"_"+page_name + "_"+intent
                payload = {"video-name": video_name, "video_id":str(self.video_id_mapping[video_name]["video_id"])}
                self.pages.addEventHandler(page_name=page_name, intent = intent, target_page=target_page, dialogue = dialogue,payload=payload )
    
    def complete_automation(self, agent_name):
        self.agent_name = agent_name
        self.agent_id = self.create_agent(display_name = agent_name)
        self.pages = InterviewerPages(flow_id = self.flow_id, cred_path=credential_path, project_id=project_id, agent_id=self.agent_id, location_id=location)
        self.intents = InterviewerIntents(cred_path=credential_path, project_id=project_id, agent_id= self.agent_id, location_id=location)
        self.create_pages()
        self.create_intents()
        self.update_pages()
        
    def temp_update(self, agent_id):
        self.agent_id = agent_id
        self.pages = InterviewerPages(flow_id = self.flow_id, cred_path=credential_path, project_id=project_id, agent_id=self.agent_id, location_id=location)
        self.intents = InterviewerIntents(cred_path=credential_path, project_id=project_id, agent_id= self.agent_id, location_id=location)
        self.update_pages()
        
    def add_a_condition_to_all_pages(self,agent_id, new_condition):
        
        self.agent_id = agent_id
        self.pages = InterviewerPages(flow_id = self.flow_id, cred_path=credential_path, project_id=project_id, agent_id=self.agent_id, location_id=location)
        all_pages = self.pages.page_name_map
        for page in all_pages:
            if page in ["END_SESSION","START_PAGE"]:
                continue 
            if "Validator" not in page :
                continue
            if page in ["higherEducation-Validator" ,"joiningDate-Validator" ]:
                continue
            # if "candidateName-Validator"not in  page:
            #     continue
            condition =  f'$request.generative.{page.split("-Validator")[0]}-output : "\\\'if_valid\\\'\: True"'
            print(page)
            self.pages.create_duplicate_conditional_routing(page,condition,new_condition)
    def add_dialogue_to_entry_fulfillment(self, page , video_id ):
        dialogue = self.video_id_mapping[video_id]["dialogue"]
        
    def add_dialogue_to_payload(self , agent_id ):
        self.agent_id = agent_id 
        self.pages = InterviewerPages(flow_id = self.flow_id, cred_path=credential_path, project_id=project_id, agent_id=self.agent_id, location_id=location)
        all_pages = self.pages.page_name_map
        for page in all_pages :
            if page in ["END_SESSION","START_PAGE"]:
                continue 
            if page != "workExperienceMapper":
                continue
            self.pages.update_add_dialogue_to_entry_fulfillment(page , self.video_id_mapping)
             
                        



if __name__ == "__main__":
    credential_path = '/home/vikash/dialogflow/DialogflowAutomation/shl-interviewer-370706-3fd104301745-new 2.json'
    project_id = "shl-interviewer-370706"
    location = "asia-south1"

    excel_path = "/home/vikash/dialogflow/DialogflowAutomation/Prat_SIA_Dialogues.xlsx"
    sheet_name = "CNX-Updated"
    video_id_mapping_path ="/home/vikash/dialogflow/DialogFlow_DB/CNX/video_dialogue_map.json"

    intents_json_path  =  "/home/vikash/dialogflow/Intents DB/cnx_screener_intents.json"
    
    location = 'us-east1'

    excel_path = "/home/vikash/dialogflow/DialogflowAutomation/Prat_SIA_Dialogues.xlsx"
    sheet_name = "SHL"
    video_id_mapping_path ="/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/video_mapping_2.json"

    automation = DialogflowAutomation(credential_path,project_id,location,excel_path,sheet_name,video_id_mapping_path,intents_json_path )
    agent_id = "6461a2f2-7fc1-4604-837a-cf571e64f6fb"
    automation.add_dialogue_to_payload(agent_id)
    
    