import pandas as pd
import json
import json
from dialogflow_cx_api.intent import InterviewerIntents
from dialogflow_cx_api.pages import InterviewerPages

credential_path = '/home/vikash/dialogflow/DialogflowAutomation/shl-interviewer-370706-3fd104301745-new 2.json'
project_id = "shl-interviewer-370706"
agent_id = "51f2bbf9-9f4c-4ec2-85be-c30231b3e55c"
location = "asia-south1"
intent_json_path = "/home/vikash/dialogflow/Intents DB/cnx_screener_intents.json"

intents = InterviewerIntents(cred_path=credential_path, project_id=project_id, agent_id=agent_id, location_id=location)
all_intents = intents.list_intents()
obj = {}
obj = open(intent_json_path)
obj = json.load(obj)
for intent in all_intents :
    tp = []
    for tp_current in intent.training_phrases :
        phrase = tp_current.parts[0].text
        temp = {
        "parts":[],
        "repeat_count" :tp_current.repeat_count,
    }
        for part in tp_current.parts:
            temp["parts"].append({"text":part.text})
        tp.append(temp)
    obj[intent.display_name] = {}
    obj[intent.display_name]["display_name"] = intent.display_name
    obj[intent.display_name]["training_phrases"] = tp
    obj[intent.display_name]["priority"] = intent.priority
    print(obj[intent.display_name])
    
with open(intent_json_path ,"w") as json_file:
    json.dump(obj , json_file)