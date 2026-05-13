#
    Dialoflow Automation

##
    Step 1:
    Create Dict for add videos data to QB,

        Structure :
            Video_name : { 
            dialogue : string, 
            section_id : number 
            section_name : string  
            page_name : string   
            } 
## 
    Step 2:      
        Upload these videos to QB and retrive video_id for respective video, and then generate JSON – video_dialogue_map JSON

        Structure :
            Video_name : { 
            video_id : number,
            dialogue : string, 
            section_id : number 
            section_name : string  
            page_name : string   
            }  

##
    Step 3: Create Agent using template Excel - create_automation_cnx.py
    With the template excel and agent name, dialogflow agent will be created  

##
    Step 4: Delete default welcome intents of Start Page manually 
    Add a sys.no-match-default and WELCOME event handler to Start Page     targeting to first page manually 
 
## 
    Step 5: Generate Synthesia videos -create_synthesia_video.py
    using json dict from video_dialogue_map.json 
    and dump synthesia_video_ids mapping in json for later downloading those videos after generation
    Generate Synthesia Videos for Rest Face and Intro also 
##
    Step 6: After 30 minutes, download those synthesia generated videos -create_synthesia_video.py
##
    Step 7: Extract Poster Image from Rest Face - extract_poster_image.py 
##
    Step 8: Update metadata of videos -(video_id and synthesia template_id) - update_metadata_of_videos.py
    video_id and template_id combinely can uniquely define a video 
    By going to Properties>Details, we can check video_id and synthesia template_id corresponding to that video 
###
    Step 9:
        Generate VTT file for generated videos - generate_vtt_files.py

