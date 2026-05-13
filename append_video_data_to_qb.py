import mysql.connector
from mysql.connector import Error
from dotenv import dotenv_values
import pandas as pd 
import math 
import json

env_vars = dotenv_values(".env")

def generate_videos_dict_for_QB(excel_path , sheet_name ):
    '''takes excel_path, sheet_name 
    and returns dict where key is video_name and is an object of dialogue, page_name , section_name, section_id
    '''
    excel_data = pd.read_excel(excel_path, sheet_name=sheet_name)
    videos_dict = {}
    options_arr = ["If_incomprehensible","If_ask_to_repeat", "If_ask_question", "If_ambiguous"]
    for index , row in excel_data.iterrows():
        page_name = row["Page Name"]
        section_id = int(row["Section ID"])
        question_id = (row["Question ID"])
        section_name = row["Section Name"]
        # print(type(question_id))
        type = row["Type"]
        if (type == "Intent Trigger"):
            intent = row["Intent"]
            video_name  = str(section_id) +"_" + page_name +  "_" + intent
            videos_dict[video_name] ={} 
            videos_dict[video_name]["dialogue"] = row["SIA Dialogues"]
            videos_dict[video_name]["page_name"] = page_name
            videos_dict[video_name]["section_name"] = section_name
            videos_dict[video_name]["section_id"] = section_id
            continue
        elif type == "Extras":
            intent = row["Intent"]
            video_name  = str(section_id) +"_" + page_name +  "_" + intent 
            videos_dict[video_name] ={} 
            videos_dict[video_name]["dialogue"] = row["SIA Dialogues"]
            videos_dict[video_name]["page_name"] = page_name
            videos_dict[video_name]["section_name"] = section_name
            videos_dict[video_name]["section_id"] = section_id
            continue
        elif type == "Event Handler":
            intent = row["Intent"]
            video_name  = str(section_id) +"_" + page_name +  "_" + intent 
            videos_dict[video_name] ={} 
            videos_dict[video_name]["dialogue"] = row["SIA Dialogues"]
            videos_dict[video_name]["page_name"] = page_name
            videos_dict[video_name]["section_name"] = section_name
            videos_dict[video_name]["section_id"] = section_id
        elif type == "Question" or type  == "Fulfilment":
            if math.isnan(question_id):
                video_name = str(section_id)+"_"+page_name + "_fulfillment"
            else :
                video_name = str(section_id)+"_"+page_name + "_fulfillment_"+str(int(question_id))
            videos_dict[video_name] ={} 
            videos_dict[video_name]["dialogue"] = row["SIA Dialogues"]
            videos_dict[video_name]["page_name"] = page_name
            videos_dict[video_name]["section_name"] = section_name
            videos_dict[video_name]["section_id"] = section_id
            for item in options_arr:
                if isinstance(row[item+"_filler"] , str ):
                    video_name = str(section_id)+"_"+page_name + "_"+item+"_filler"
                    videos_dict[video_name] ={} 
                    videos_dict[video_name]["dialogue"] =row[item+"_filler"]
                    videos_dict[video_name]["page_name"] = page_name
                    videos_dict[video_name]["section_name"] = section_name
                    videos_dict[video_name]["section_id"] = section_id
                if isinstance(row[item+"_question"], str ):
                    video_name = str(section_id)+"_"+page_name + "_"+item+"_question"
                    videos_dict[video_name] ={} 
                    videos_dict[video_name]["dialogue"] = row[item+"_question"]
                    videos_dict[video_name]["page_name"] = page_name
                    videos_dict[video_name]["section_name"] = section_name
                    videos_dict[video_name]["section_id"] = section_id
            if isinstance(row["Partial Video 1"] , str ):
                video_name = "partial_"+ page_name + "_1"
                videos_dict[video_name] ={} 
                videos_dict[video_name]["dialogue"] = row["Partial Video 1"]
                videos_dict[video_name]["page_name"] = page_name
                videos_dict[video_name]["section_name"] = section_name
                videos_dict[video_name]["section_id"] = section_id
            if isinstance(row["Partial Video 2"] , str ):
                video_name = "partial_"+ page_name + "_2"
                videos_dict[video_name] ={} 
                videos_dict[video_name]["dialogue"] = row["Partial Video 2"]
                videos_dict[video_name]["page_name"] = page_name
                videos_dict[video_name]["section_name"] = section_name
                videos_dict[video_name]["section_id"] = section_id
    videos_dict["technicalProblem"] ={
    "dialogue": "It seems like I am unable to hear you clearly. Please check your microphone settings and make sure you are in a quiet room with a stable internet connection before responding.",
    }
    videos_dict["communicationProblem"] = {
    "dialogue": "I'm sorry, I couldn't understand you.  Could you please speak more clearly?",
    }
    videos_dict["repeat_filler"] = {
    "dialogue": "Let me repeat my question:",
    }
    return videos_dict

excel_path = "/home/vikash/dialogflow/inverviewer-nlp-dialogflow/Prat_SIA_Dialogues.xlsx"
sheet_name = "CNX-Updated"
dict = generate_videos_dict_for_QB(excel_path, sheet_name) 
json_path = "/home/vikash/dialogflow/Testing/dict.json"
with open(json_path, "w") as outfile:
    json.dump(dict, outfile)



# try:
#     # Establish the connection
#     connection = mysql.connector.connect(
#         host=env_vars.get("qb_db_host"),
#         database=env_vars.get("qb_db_name"),
#         user=env_vars.get("qb_db_user"),
#         password=env_vars.get("qb_db_password"),
#     )

#     if connection.is_connected():
#         print("Connected to MySQL database")

#         # Create a cursor object
#         cursor = connection.cursor()

#         # Execute a query
#         cursor.execute("SELECT DATABASE();")

#         # Fetch one result
#         record = cursor.fetchone()
#         print("You're connected to database: ", record)

# except Error as e:
#     print("Error while connecting to MySQL", e)
# finally:
#     if (connection.is_connected()):
#         cursor.close()
#         connection.close()
#         print("MySQL connection is closed")
 