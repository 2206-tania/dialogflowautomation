import json 
import pandas as pd
json_path ="/home/vikash/dialogflow/DialogFlow_DB/CNX/video_dialogue_map.json"
json_data = open(json_path)
json_data = json.load(json_data)
excel_data = []
agent_id = "8d62948e-b581-4e4c-bfaa-8686c43539de"
for item in json_data.keys():
    try:
        if item == "technicalProblem" or item == "communicationProblem":
            excel_data.append({"Video ID":json_data[item]["video_id"] , "Video Name":item , "Dialogue":json_data[item]["dialogue"], "Agent Id":agent_id})
            continue
        excel_data.append({"Video ID":json_data[item]["video_id"] , "Video Name":item , "Dialogue":json_data[item]["dialogue"], "Section Name":json_data[item]["section_name"],"Page Name":json_data[item]["page_name"],"Agent Id":agent_id})
    except:
        print(item)
        

df = pd.DataFrame(excel_data)
df.to_excel("/home/vikash/dialogflow/DialogFlow_DB/CNX/Final Video Mapping.xlsx", index=False)