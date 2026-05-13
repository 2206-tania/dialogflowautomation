import json
import os
import pandas as pd
import azure.cognitiveservices.speech as speechsdk
from azure.cognitiveservices.speech import SpeechConfig, AudioConfig, SpeechRecognizer, OutputFormat
import time
from num2words import num2words
import subprocess
from dotenv import dotenv_values


class VTT_Automation:
    def __init__(self , dialogue_mapping_path , output_audios_base_path , list_of_videos_to_generate_vtt , videos_base_path, raw_azure_transcript_path ,word_level_timestamps_path , vtt_files_base_path   ):
        self.dialogue_mapping_path = dialogue_mapping_path
        self.dialogue_mapping = open(dialogue_mapping_path)
        self.dialogue_mapping = json.load(self.dialogue_mapping)
        env_vars = dotenv_values(".env")
        self.subscription = env_vars.get("azure_speech_to_text_subscription")
        self.output_audios_base_path = output_audios_base_path
        self.list_of_videos_to_generate_vtt = list_of_videos_to_generate_vtt
        self.videos_base_path = videos_base_path
        self.raw_azure_transcript_path = raw_azure_transcript_path
        self.word_level_timestamps_path = word_level_timestamps_path
        self.word_level_timestamps = open(self.word_level_timestamps_path)
        self.word_level_timestamps = json.load(self.word_level_timestamps)
        self.transcript_res = open(self.raw_azure_transcript_path)
        self.transcript_res = json.load(self.transcript_res)
        self.vtt_files_base_path = vtt_files_base_path
    
    def extract_audio_from_video(self, video_path, audio_output_path):
        """
        Extract audio from a video file using FFmpeg and save it in WAV format with the best quality.

        :param video_path: Path to the input video file.
        :param audio_output_path: Path to save the extracted audio file (should have .wav extension).
        """
        # Command to extract audio and save as WAV using FFmpeg with the best quality
        command = [
            'ffmpeg',
            '-i', video_path,        # Input video file
            '-vn',                   # No video
            '-acodec', 'pcm_s24le',  # Audio codec (PCM signed 24-bit little-endian for best quality)
            '-ar', '96000',          # Audio sampling rate (96kHz for high quality)
            '-ac', '2',              # Number of audio channels
            
            '-y',audio_output_path        # Output audio file in WAV format
        ]
        
        # Run the command
        subprocess.run(command, check=True)
        
        print(f"Audio extracted successfully and saved to {audio_output_path}")
        

    def speech_recognize_continuous_from_file(self , file_path, language  , phrase_list = []):
        # Create a speech config
        speech_config = SpeechConfig(subscription = self.subscription, region="eastus")
        speech_config.speech_recognition_language = language
        
        # Set the output format
        speech_config.output_format = OutputFormat.Detailed

        # Create an audio config
        audio_config = AudioConfig(filename=file_path)

        # enable diction
        speech_config.enable_dictation()

        # Create a speech recognizer
        speech_recognizer = SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)
        phrase_list_grammar = speechsdk.PhraseListGrammar.from_recognizer(speech_recognizer)
        for item in phrase_list:
            phrase_list_grammar.addPhrase(item.lower())
        done = False
        final_script = []
        final_script_conf = []
        final_json = []

        def stop_cb(evt):
            nonlocal done
            done = True

        def recognised(evt):    
            json_rec = json.loads(evt.result.json)
            word_stat = []
            display = json_rec['NBest'][0]['Display']
            conf = json_rec['NBest'][0]['Confidence']
            word_stat.append(display)
            word_stat.append(conf)
            final_script_conf.append(word_stat)
            final_script.append(evt.result.text)
            final_json.append(json_rec)
            

            # print("Recognized text so far: ", ' '.join(final_script))

            # print(json_rec, json_rec.reason, "Reason from recognised")

            if json_rec.reason == speechsdk.ResultReason.Canceled:
                cancellation_details = json_rec.cancellation_details
                if cancellation_details.reason == speechsdk.CancellationReason.Error:
                    # This indicates a speech recognition error
                    print(f"CancellationReason: {cancellation_details.reason}")
                    print(f"ErrorCode: {cancellation_details.reason}")
                    print(f"ErrorDetails: {cancellation_details.reason}")
                else:
                    # This indicates a non-error cancellation, such as user interruption
                    print(f"CancellationReason: {cancellation_details.reason}")


        def recognising(evt):
            c=0

        # Connect callbacks to the events fired by the speech recognizer
        speech_recognizer.recognizing.connect(lambda evt: recognising(evt))
        speech_recognizer.recognized.connect(lambda evt: recognised(evt))
        speech_recognizer.session_started.connect(lambda evt: print('SESSION STARTED {}'.format(evt)))
        speech_recognizer.session_stopped.connect(lambda evt: print('SESSION STOPPED {}'.format(evt)))
        speech_recognizer.canceled.connect(lambda evt: print('CANCELED {} from callback'.format(evt.cancellation_details.reason)))

        # stop continuous recognition on either session stopped or canceled events
        speech_recognizer.session_stopped.connect(stop_cb)
        speech_recognizer.canceled.connect(stop_cb)

        # Start continuous speech recognition
        speech_recognizer.start_continuous_recognition()
        
        while not done:
            time.sleep(.5)
        return  final_json
    
    def get_word_level_timestamps(self,file  , phrase_list ):
        audio_path = self.output_audios_base_path+ "/" + file +".wav"
        res = self.speech_recognize_continuous_from_file(audio_path , "en-US" , phrase_list  )
        return res[0]["NBest"][0]["Words"] , res
    
    def isAlpbhabet(self, a):
        if (a >='a' and a <='z') or (a >='A' and a <='Z'):
            return True
        return False
    
    # converting numbers to words, removing extra characters
    def rephrase_dialogue(self,dialogue , numbers_dict):
        last_word = ""
        new_dialogue = ""
        for char in dialogue:
            if char <'9' and char>='0':
                last_word+= char
            elif last_word.strip() != "":
                # replace it with text 
                number = int(last_word)
                text = num2words(number)
                text_arr = text.split(" ")
                updated_text = "_".join(text_arr)
                new_dialogue += updated_text 
                new_dialogue += char
                numbers_dict[updated_text] = last_word
                last_word= ""
            else :
                new_dialogue += char 
        return new_dialogue
    def generate_srt_words(self,words , dialogue):
        dialogue = dialogue
        azure_index = 0
        dialogue_index =0
        azure_word_index =0
        final_timestamps = []
        current_word = ""
        current_srt_word = words[0]
        # character at dialogue string
        numbers_dict = {"_plus_" :"+"}
        dialogue = dialogue.replace("+" ,"_plus_" )
        new_dialogue = self.rephrase_dialogue(dialogue , numbers_dict)
        dialogue = new_dialogue
        
        for i in range(len(words)):
            words[i]["Word"] = words[i]["Word"].strip()
            
        while (azure_index < len(words) and dialogue_index < len(dialogue)):
            if dialogue[dialogue_index] != ' ' and self.isAlpbhabet(dialogue[dialogue_index])== False:
                current_word += dialogue[dialogue_index]
                dialogue_index +=1
                continue
            elif (dialogue[dialogue_index] ==' ' and azure_word_index >= len(words[azure_index]["Word"]) ):
                current_srt_word["Word"] = current_word
                for item in numbers_dict:
                    current_srt_word["Word"] = current_srt_word["Word"].replace(item ,numbers_dict[item] )
                final_timestamps.append(current_srt_word)
                current_word = ""
                azure_index +=1 
                dialogue_index +=1 
                azure_word_index =0
                if (azure_index < len(words)):
                    current_srt_word = words[azure_index]
                continue
            elif dialogue[dialogue_index] ==' ' and azure_word_index ==0 :
                current_word += dialogue[dialogue_index]
                dialogue_index += 1
            
            elif self.isAlpbhabet(dialogue[dialogue_index]) and azure_word_index >= len(words[azure_index]["Word"]):
                azure_index +=1 
                current_srt_word["Duration"] += words[azure_index]["Duration"]
                azure_word_index =0
            
            elif self.isAlpbhabet(words[azure_index]["Word"][azure_word_index])== False :
                azure_word_index += 1 
                continue
            
            elif azure_word_index < len(words[azure_index]["Word"]) and words[azure_index]["Word"][azure_word_index].lower() == dialogue[dialogue_index].lower():
                current_word += dialogue[dialogue_index]
                azure_word_index += 1
                dialogue_index += 1
            
            else :
                return False 
        current_srt_word["Word"] = current_word
        if current_word.strip() != "":
            for item in numbers_dict:
                current_srt_word["Word"]= current_srt_word["Word"].replace(item ,numbers_dict[item] )
            final_timestamps.append(current_srt_word)
        return final_timestamps
    
    def format_timestamp(self , time ):
        # Convert seconds to the format HH:MM:SS,MS
        milliseconds = time // 10000
        total_seconds = milliseconds // 1000
        ms = milliseconds % 1000
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"
    
    def number_of_words_in_text(self , text):
        words = text.split()
        return len(words)
    
    def generate_vtt(self, word_timestamps, threshold=200):
        vtt_content = ['WEBVTT\n']
        current_entry = {"start_time": None, "end_time": None, "text": ""}
        
        for entry in word_timestamps :
            start_time = entry["Offset"]
            duration = entry["Duration"]
            end_time = start_time + duration
            text = entry["Word"]

            if current_entry["start_time"] is None:
                current_entry["start_time"] = start_time
                current_entry["end_time"] = end_time
                current_entry["text"] = text
            else:
                if (start_time - current_entry["end_time"])/10000 <= threshold  and self.number_of_words_in_text(current_entry["text"]) < 5:
                    current_entry["end_time"] = end_time
                    current_entry["text"] += " " + text
                else:
                    vtt_content.append(f"{self.format_timestamp(current_entry['start_time'])} --> {self.format_timestamp(current_entry['end_time'])}")
                    vtt_content.append(current_entry["text"])
                    vtt_content.append("")
                    current_entry = {"start_time": start_time, "end_time": end_time, "text": text}
        
        # Append the last entry
        if current_entry["text"]:
            vtt_content.append(f"{self.format_timestamp(current_entry['start_time'])} --> {self.format_timestamp(current_entry['end_time'])}")
            vtt_content.append(current_entry["text"])
            vtt_content.append("")

        return "\n".join(vtt_content)

        
    def automation(self   ):
        # extract_audios
        for video in self.list_of_videos_to_generate_vtt :
            video_path = self.videos_base_path + "/" + video + ".mp4"
            audio_path = self.output_audios_base_path + "/" + video + ".wav"
            print("Extracting Audio for Video: ",video)
            self.extract_audio_from_video(video_path ,audio_path)
            
        # Generating word level timestamps 
        for audio in self.list_of_videos_to_generate_vtt:
            if audio == "Rest_Face":
                continue
            audio_path = self.output_audios_base_path + "/" + video + ".wav"
            response = self.get_word_level_timestamps(audio ,[])
            self.word_level_timestamps[audio] = response[0]
            self.transcript_res[audio] = response[1]
            
        # dumping raw azure response 
        with open(self.raw_azure_transcript_path, "w") as outfile:
            json.dump(self.transcript_res ,outfile )

        # dumping word_level_timestamps
        with open(self.word_level_timestamps_path, "w") as outfile:
            json.dump(self.word_level_timestamps ,outfile )
            
        self.error_generating_srt = []
        for item in self.list_of_videos_to_generate_vtt :
            dialogue = self.dialogue_mapping[item]["dialogue"].strip()
            ans = self.generate_srt_words(self.word_level_timestamps[item] ,dialogue)
            if type(ans) == type(False):
                self.error_generating_srt.append(item)
                continue 
            final = self.generate_vtt(ans)
            
            with open(self.vtt_files_base_path+"/" + item +".vtt", "w") as vtt_file:
                vtt_file.write(final)
                
        # Error in mapping azure transcript words to main dialogues 
        print("Error in generating SRT ",len(self.error_generating_srt),self.error_generating_srt )
        
        # Generating word level timestamps with giving phrase list 
        for item in self.error_generating_srt :   
            file = item + ".wav"
            try:
                dialogue = self.dialogue_mapping[item]["dialogue"].strip()
                response = self.get_word_level_timestamps(file ,self.audio_base_path,dialogue.split())
                self.word_level_timestamps[item] = response[0]
                self.transcript_res[item] = response[1]
            except:
                print("Error in transcript" , file)
        
        # Generating SRT Files for those audio whose azure transcript words were not matching with main dialogue  
        for item in self.error_generating_srt :
            dialogue = self.dialogue_mapping[item]["dialogue"].strip()
            
            ans = self.generate_srt_words(self.word_level_timestamps[item] ,dialogue  )
            if type(ans) == type(False):
                print("Unable to azure transcript to main dialogue again")
                continue 
            final = self.generate_vtt(ans)
            
            with open(self.vtt_files_base_path +"/"+ item +".vtt", "w") as vtt_file:
                vtt_file.write(final)
                
        print("VTT file created successfully.")
    


dialogue_mapping_path ="/home/vikash/dialogflow/DialogFlow_DB/CNX/video_dialogue_map.json"
output_audios_base_path = "/home/vikash/dialogflow/DialogFlow_DB/CNX/Audios"
videos_base_path = "/home/vikash/dialogflow/DialogFlow_DB/CNX/Landscape/Videos"
list_of_videos_to_generate_vtt =['2_referralName_fulfillment_1']



# temp_arr = os.listdir(videos_base_path)
# for item in temp_arr:
#     if item == "poster.png":
#         continue
#     list_of_videos_to_generate_vtt.append(item.split(".mp4")[0])
    
raw_azure_transcript_path ="/home/vikash/dialogflow/DialogFlow_DB/CNX/SRT/azure_transcript.json"
word_level_timestamps_path = "/home/vikash/dialogflow/DialogFlow_DB/CNX/SRT/word_level_timestamps.json"
vtt_files_base_path ="/home/vikash/dialogflow/DialogFlow_DB/CNX/SRT/vtt_files"





automation = VTT_Automation(dialogue_mapping_path , output_audios_base_path , list_of_videos_to_generate_vtt , videos_base_path, raw_azure_transcript_path ,word_level_timestamps_path , vtt_files_base_path )
automation.automation()