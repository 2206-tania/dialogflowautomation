from openai import OpenAI
import ast 
from dotenv import dotenv_values
import json

env_vars = dotenv_values(".env")
api_key = env_vars.get("openai_key")

def post_processing(res):
  start =0 
  end = len(res)-1
  while(res[start]!='['):
    start+=1
  while(res[end]!=']'):
    end -=1
  if (start>=end):
    return "[]"
  return res[start:end+1]

def get_training_phrases(title , description, count_of_training_phrases):
  ''' takes title and description and list of training phrases for training intent 
  '''
  client = OpenAI(api_key=api_key)
  prompt = f""""
  Overview of Task :
  You are creating an AI Interviewer that will ask candidates questions and map their answers to specific intents. To train your AI model, you need to collect {count_of_training_phrases} training phrases for each intent based on its title and description.
  Please provide a list of diverse and representative training phrases for the given intent, including examples of broken English commonly spoken by an Indian. Aim for a variety of examples that capture the essence of the intent described above.
  Output Format : ["training phrase 1","training phrase 2", "training phrase 3"]
  Description : {description} 
  Title : {title}
  Example 1 :
    Input :
      description : This intent will capture when candidate dont get the bot statement and asks for repeat  ,
      title : sys.repeat
    Output :
      ["Repeat that, please.", "Say that again.", "I didn't catch that, could you repeat it?", "One more time, please.", "Sorry, what was that?", "Pardon me?"]
  Example 2:
    Input :
      description : This intent captures information about the candidate's previous job experiences, including roles, responsibilities, and duration.,
      title : Work Experience 
    Output :
      ['I have worked as a software engineer at XYZ company for 3 years','My last job was a project manager at ABC Corp.I worked there for 3 years']

  **IMPORTANT THINGS TO REMEMBER**
    Output should be an list of string, with no extra string to be returned with the output.
     
  """

  completion = client.chat.completions.create(
  model="gpt-4o",
  messages=[
    {"role": "system", "content": "You have to generate training phrases for training AI model based on the description and title of an intent given by user, only return a list of all the training phrases for that intent"},
    {"role": "user", "content": f"{prompt}"}
  ]
  )
  
  raw_response_json_path = "/home/vikash/dialogflow/GPT_Response_DB/raw_response.json"
  parsed_response_json_path = "/home/vikash/dialogflow/GPT_Response_DB/parsed_response.json"
  raw_response = open(raw_response_json_path)
  raw_response = json.load(raw_response)
  parsed_response = open(parsed_response_json_path)
  parsed_response = json.load(parsed_response)
  
  response =  completion.choices[0].message.content
  raw_response["response"].append({title:{"description":description, "phrases":response}})
  print(response)
  response = post_processing(response)
  response_arr = ast.literal_eval(response)
  parsed_response["response"].append({title :{"description":description,"phrases": response_arr}})
  
  out_raw = open(raw_response_json_path,"w")
  json.dump(raw_response, out_raw, indent = 4)
  
  out_parsed = open(parsed_response_json_path,"w")
  json.dump(parsed_response,out_parsed,indent=4)
  
  return response_arr 


# title = "job Role Responsibilities"
# description =""
# count = 10
# res = get_training_phrases(title , description,  count)
# print(res)


