import requests
import json
import pandas as pd 
import math
from dotenv import dotenv_values


class SynthesiaVideoGenerator :
    def __init__(self    ):
        env_vars = dotenv_values(".env")
        self.API_KEY = env_vars.get("synthesia_api_key")


    def create_video_using_template(self,videoname ,templateId, dialogue ):
        '''takes videoname, templateId, dialogue 
        and returns synthesia video id
        '''
        url = "https://api.synthesia.io/v2/videos/fromTemplate"
        headers = {
            "Authorization": f"{self.API_KEY}",
            "Content-Type": "application/json",
        }
        data = {
            "test": False,
            "title": videoname,
            "description": dialogue,
            "templateId": templateId,
            "visibility": "private",
            "callbackId": "pratyaksh.dubey@shl.com",
            "templateData": {
                        "script": dialogue,
                        
                    },

        }

        response = requests.post(url, headers=headers, data=json.dumps(data))

        if response.status_code == 201:
            print("Success!")
            print(response.json()["id"])
        else:
            print("Error:", response.status_code)
            print(response)
            print(response.json())
        
        return response.json()

    def generate_rest_face(self,videoname ,templateId ):
        '''takes videoname, templateId 
        and returns synthesia video id
        '''
        dialogue = '<break time=\"0.5s\"/> <gesture label=\"nod\"/> '
        return self.create_video_using_template(videoname , templateId,dialogue)

    def generate_intro_video(self,video_name , templateId):
        '''takes videoname, templateId 
        and returns synthesia video id
        '''
        dialogue = 'Hi! It’s nice to meet you! I am Sia, a digital interviewer. In this ten minute interview, I will ask about your work experience, education, and qualifications. <break time=\"0.4s\"/> Your interview video and audio will be recorded. It is recommended that you be in a quiet room with a stable internet connection and respond clearly using English. <break time=\"0.6s\"/> When you are ready, please click next. I look forward to speaking with you!'
        return self.create_video_using_template(video_name , templateId, dialogue)
        
    def download_video(self,video_id , video_name, download_directory):
        '''takes synthesia video id, video name , download directory 
        and it will save the video in the directory with video_name.mp4
        '''
        # download_directory -- just pass main folder only 
        # download_directory ="/home/vikash/dialogflow/downloaded_videos_2"
        headers = {
            "Authorization": f"{self.API_KEY}",
            "Content-Type": "application/json",
        }
        
        vid_response = requests.get(f'https://api.synthesia.io/v2/videos/'+ video_id + '', headers=headers)
        download_url = vid_response.json()['download']
        with requests.get(download_url, stream=True) as r:
                r.raise_for_status()
                with open("{}/{}".format(download_directory,video_name+'.mp4'), "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)


    def generate_video_ids(self ,excel_path , sheet_name ,video_id_start):
        '''takes excel_path, sheet_name and the video_id start 
        and returns dict where key is video_name and is an object of video_id , dialogue, page_name , section_name, section_id
        '''
        video_id = video_id_start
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
                videos_dict[video_name]["video_id"] = video_id
                video_id +=1
                continue
            elif type == "Extras":
                intent = row["Intent"]
                video_name  = str(section_id) +"_" + page_name +  "_" + intent 
                videos_dict[video_name] ={} 
                videos_dict[video_name]["dialogue"] = row["SIA Dialogues"]
                videos_dict[video_name]["page_name"] = page_name
                videos_dict[video_name]["section_name"] = section_name
                videos_dict[video_name]["section_id"] = section_id
                videos_dict[video_name]["video_id"] = video_id
                video_id +=1
                continue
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
                videos_dict[video_name]["video_id"] = video_id
                video_id +=1
                for item in options_arr:
                    if isinstance(row[item+"_filler"] , str ):
                        video_name = str(section_id)+"_"+page_name + "_"+item+"_filler"
                        videos_dict[video_name] ={} 
                        videos_dict[video_name]["dialogue"] =row[item+"_filler"]
                        videos_dict[video_name]["page_name"] = page_name
                        videos_dict[video_name]["section_name"] = section_name
                        videos_dict[video_name]["section_id"] = section_id
                        videos_dict[video_name]["video_id"] = video_id
                        video_id +=1
                    if isinstance(row[item+"_question"], str ):
                        video_name = str(section_id)+"_"+page_name + "_"+item+"_question"
                        videos_dict[video_name] ={} 
                        videos_dict[video_name]["dialogue"] = row[item+"_question"]
                        videos_dict[video_name]["page_name"] = page_name
                        videos_dict[video_name]["section_name"] = section_name
                        videos_dict[video_name]["section_id"] = section_id
                        videos_dict[video_name]["video_id"] = video_id
                        video_id +=1
                if isinstance(row["Partial Video 1"] , str ):
                    video_name = "partial_"+ page_name + "_1"
                    videos_dict[video_name] ={} 
                    videos_dict[video_name]["dialogue"] = row["Partial Video 1"]
                    videos_dict[video_name]["page_name"] = page_name
                    videos_dict[video_name]["section_name"] = section_name
                    videos_dict[video_name]["section_id"] = section_id
                    videos_dict[video_name]["video_id"] = video_id
                    video_id +=1
                if isinstance(row["Partial Video 2"] , str ):
                    video_name = "partial_"+ page_name + "_2"
                    videos_dict[video_name] ={} 
                    videos_dict[video_name]["dialogue"] = row["Partial Video 2"]
                    videos_dict[video_name]["page_name"] = page_name
                    videos_dict[video_name]["section_name"] = section_name
                    videos_dict[video_name]["section_id"] = section_id
                    videos_dict[video_name]["video_id"] = video_id
                    video_id +=1
        videos_dict["technicalProblem"] ={
        "dialogue": "It seems like I am unable to hear you clearly. Please check your microphone settings and make sure you are in a quiet room with a stable internet connection before responding.",
        "video_id":video_id
        }
        video_id +=1 
        videos_dict["communicationProblem"] = {
        "dialogue": "I'm sorry, I couldn't understand you.  Could you please speak more clearly?",
        "video_id":video_id
        }
        video_id+=1
        print(videos_dict)
        return videos_dict
    
    def dump_video_ids_json(self,excel_path ,sheet_name,video_ids_start, video_ids_json_path):
        """
        takes excel_path , sheet_name , and video_ids_start, and path to dump the videos_ids_json 
        and dumps the videos_ids json keys of the json are video_names, and value will contain dialogue, page_name , section_name , section_id
        """
        videos_dict = self.generate_video_ids(excel_path,sheet_name,video_ids_start)
        with open(video_ids_json_path,"w") as f:
            json.dump(videos_dict , f, indent=4)

    def generate_all_videos_and_dump_synthesia_id(self ,videos_dict , templateId ,synthesia_id_json_path  ):
        """
        takes videos_dict, templateId, path of json in which synthesia mapping is stored and generates video and dumps the synthesia_id to the json
        example videos_dict : {
            "1_introductionMapper_fulfillment": {
            "dialogue": "Hello and welcome. My name is Sia and I am Concentrix's digital Interviewer. ",
            "page_name": "introductionMapper",
            "section_name": "introduction",
            "section_id": 1,
            "video_id": 423
            },
        }
        dialogue is the only required key, other are optional , others are not required here
        """
        synthesia_id_dict = open(synthesia_id_json_path)
        synthesia_id_dict = json.load(synthesia_id_dict)
        for item in videos_dict.keys():
            if videos_dict[item]["dialogue"].strip() in synthesia_id_dict.keys():
                continue 
            dialogue=videos_dict[item]["dialogue"].strip()
            if dialogue == "":
                continue
            print(item, dialogue)
            res = self.create_video_using_template(videoname= item , templateId=templateId, dialogue=dialogue)
            synthesia_id_dict[dialogue] = res["id"]
            with open(synthesia_id_json_path, 'w') as fp:
                json.dump(synthesia_id_dict, fp) 
    
    def download_all_videos ( self , videos_dict ,synthesia_id_json_path , download_directory ):
        """
        takes videos_dict to be downloaded and synthesia_id mapping json path for downloading, and download directory for downloading these videos 
        and save videos whose synthesia_ids are available and prints videos names of those whose synthesia_ids are not present
        example videos_dict : {
            "1_introductionMapper_fulfillment": {
            "dialogue": "Hello and welcome. My name is Sia and I am Concentrix's digital Interviewer. ",
            "page_name": "introductionMapper",
            "section_name": "introduction",
            "section_id": 1,
            "video_id": 423
            },
        }
        dialogue is the only required key, other are optional , others are not required here
        """
        not_downloaded_arr = []
        synthesia_id_dict = open(synthesia_id_json_path)
        synthesia_id_dict = json.load(synthesia_id_dict)
        for item in videos_dict.keys():
            if videos_dict[item]["dialogue"].strip() in synthesia_id_dict:
                dialogue =videos_dict[item]["dialogue"].strip()
                print(item ,dialogue )
                synthesia_video_id = synthesia_id_dict[dialogue]
                self.download_video(video_id =synthesia_video_id ,video_name = item ,download_directory =download_directory  )
            else :
                not_downloaded_arr.append(item)
        
        print("Unable to find synthesia ids of videos :")
        print(not_downloaded_arr)

landscape = "0e3ccac8-1519-444b-aa38-a1f99e6c0a52"
portrait = "039b43fd-5038-4a24-b525-67a8cf8cfd17"

# SHL Generic
landscape = "8e5d41d6-32cd-48a3-b7aa-5b5115060c61"
portrait = "455123d4-fc8d-4398-944b-19ac698575ee"


synthesia_landscape_json_path = "/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Landscape/synthesia_video_id_mapping.json"
synthesia_portrait_json_path = "/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Portrait/synthesia_video_id_mapping.json"


synthesia = SynthesiaVideoGenerator()
dict = {'1_candidateName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '2_referralName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateCity_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateHobbies_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_candidateQualification_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_higherEducation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousOrganization_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousTenure_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_reasonForLeaving_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousSalary_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_candidateDocuments_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '6_freeSpeechQuestion_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rolePreference_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rotationalShift_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_willingToRelocate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_officePresence_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_salaryExpectation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_joiningDate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '8_candidateQnA_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my response.'}, '2_employeeID_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}}
# synthesia.generate_all_videos_and_dump_synthesia_id(dict , landscape ,synthesia_landscape_json_path )
# synthesia.generate_all_videos_and_dump_synthesia_id(dict , portrait ,synthesia_portrait_json_path )
# landscape_dwnld_path ="/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Landscape/Videos"
# portrait_dwnld_path ="/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Portrait/Videos"
# synthesia.download_all_videos(dict,synthesia_landscape_json_path,landscape_dwnld_path  )
# synthesia.download_all_videos(dict, synthesia_portrait_json_path,portrait_dwnld_path  )





