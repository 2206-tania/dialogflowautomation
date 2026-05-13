
# import ffmpeg
# import moviepy.editor as mpe
import subprocess
import pandas as pd
import os
import json 

def edit_video_metadata(video_file_path, title, subtitle, output_path):
    """
    takes video_dile_path, title to add , subtitle to add , and output
    and it will update meta data of the video and it to the output_path 
    """
    output_file_path = os.path.join(os.path.dirname(output_path), "temp.mp4")
    # add also this for adding title 
    "-metadata", f"title={title}",
    subprocess.call([
        "ffmpeg",
        "-y",
        "-i", video_file_path,
        "-metadata", f"title={title}",
        "-metadata",f"comment={subtitle}",
        '-y',output_file_path,
    ])

    os.rename(output_file_path, output_path)
    print("Video metadata updated.")

video_dialogue_mapping_path = "/home/vikash/dialogflow/DialogFlow_DB/CNX/video_dialogue_map.json"
video_dialogue_mapping = open(video_dialogue_mapping_path)
video_dialogue_mapping = json.load(video_dialogue_mapping)
fillers_path = "/home/vikash/dialogflow/DialogflowAutomation/fillers_new.xlsx"
df = pd.read_excel(fillers_path)
temp_dialogue_mapping = dict(zip(df['partial_speech_name'], df['Filler']))
video_dialogue_mapping = {}
for item in temp_dialogue_mapping:
    video_dialogue_mapping[item] = {}
    video_dialogue_mapping[item]["dialogue"] = temp_dialogue_mapping[item]
print(video_dialogue_mapping)
template_id = "8e5d41d6-32cd-48a3-b7aa-5b5115060c61"
error_arr= []
videos_path = ""
files = os.listdir(videos_path)

video_base_path ="" 
for file in files:
    name = file.split(".mp4")[0]
    if name == "Rest_Face" or name == "poster.png":
        continue
    try:
        video_file_path = video_base_path + "/" +name +".mp4"
        output_path= video_file_path
        
        
        title = ""
        subtitle = str(video_dialogue_mapping[name]["video_id"]) + ";" + template_id + ";" 
        print(name , title , subtitle )
        
        edit_video_metadata(video_file_path,title , subtitle , output_path)
        print(video_file_path)
    except:
        error_arr.append(name)
    
print(error_arr)
print(len(error_arr))




