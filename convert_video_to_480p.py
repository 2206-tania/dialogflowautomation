import os
import subprocess
from uu import Error


def reduce_video_resolution(input_video_path, output_video_path, target_resolution="640x480"):
  subprocess.call(["ffmpeg","-i",input_video_path,"-filter:v","scale=",target_resolution,"-c:a","copy",output_video_path], shell=True)
  try:      
    target_resolution = "640x480"
    command = 'ffmpeg -y -i "'+input_video_path+'" -filter:v scale='+target_resolution+' -c:a copy "'+output_video_path+'"'
    subprocess.call(command, shell=True)
    print("Video resolution reduced for file "+input_video_path)
  except:
        print(Error)

   
  
base_path = "/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Portrait/Videos"
output_base_path = "/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Portrait/Videos_480"

dict = {'1_candidateName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '2_referralName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateCity_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateHobbies_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_candidateQualification_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_higherEducation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousOrganization_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousTenure_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_reasonForLeaving_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousSalary_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_candidateDocuments_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '6_freeSpeechQuestion_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rolePreference_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rotationalShift_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_willingToRelocate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_officePresence_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_salaryExpectation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_joiningDate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '8_candidateQnA_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my response.'}, '2_employeeID_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}}
for file in dict :
    file += ".mp4"
    video_path = base_path + "/" + file 
    output_path =  output_base_path + "/" + file 
    print(video_path , output_path)
    target_resolution = "640x480"
    print(video_path)
    print(output_path)
    reduce_video_resolution(video_path, output_path, target_resolution )
    

arr = []
for file in dict :
  file += ".mp4"    
  arr.append(file)
  
print(arr)
print(len(arr))