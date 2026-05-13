from typing import Dict, List
from google.cloud import dialogflowcx_v3
from google.cloud.dialogflowcx_v3.types import session

from dialogflow_cx_api.base import InterviewerMain

class InterviewerSession(InterviewerMain):
    def __init__(self, session_id, **kwargs):
        super().__init__(**kwargs)
        
        self.client_async = dialogflowcx_v3.SessionsAsyncClient(credentials=self.scoped_credentials,client_options=self.client_options)
        self.client = dialogflowcx_v3.SessionsClient(credentials=self.scoped_credentials,client_options=self.client_options)
        self.session_path = f"{self.parent_value}/sessions/{session_id}"
        self.session_id = session_id
    
    
    async def detect_inent_texts_async(self, text, language_code, page_curr=None, params=None):
        """Returns the result of detect intent with texts as inputs (Async Version, to be used for production).
        Using the same `session_id` between requests allows continuation
        of the conversation."""
        
        query_input = dialogflowcx_v3.QueryInput()
        query_input.text.text = text
        query_input.language_code = language_code
        
        param_input = dialogflowcx_v3.QueryParameters(current_page=page_curr)
        
        if params:
            param_input.parameters = params
        
        request = dialogflowcx_v3.DetectIntentRequest(
            session=self.session_path, query_input=query_input, query_params=param_input
        )
        
        response = await self.client_async.detect_intent(request=request)


        return response
        
    
    def detect_stream_intent_text(self, query, language_code):
        """Streaming text from websocket returns partial response
        Session_id used should be same for a particular session
        """
        text_input = session.TextInput(text=query)
        query_input = session.QueryInput(text=text_input, language_code=language_code)
        
        raise NotImplemented
    
    def detect_intent_texts(self, texts, language_code, page_curr=None, params=None):
        """Returns the result of detect intent with texts as inputs.
        Using the same `session_id` between requests allows continuation
        of the conversation."""

        # print(f"Session path: {self.session_path}\n")

        responses = []

        for text in texts:
            text_input = session.TextInput(text=text)
            query_input = session.QueryInput(text=text_input, language_code=language_code)
            param_input = session.QueryParameters(current_page=page_curr)
            request = session.DetectIntentRequest(
                session=self.session_path, query_input=query_input, query_params=param_input
            )
            response = self.client.detect_intent(request=request)
            responses.append(response)

            # print("=" * 20)
            # print(f"Query text: {response.query_result.text}")
            # response_messages = [
            #     " ".join(msg.text.text) for msg in response.query_result.response_messages
            # ]
            # print(f"Response text: {' '.join(response_messages)}\n")

        return responses
    
    def match_intent_text(self, session_id, query_text, language_code, cur_page=None, query_params=None):
        session_path = f"{self.parent_value}/sessions/{session_id}"
        print(f"Session path: {session_path}\n")
        
        query_input_text = session.TextInput(text=query_text)
        query_input = session.QueryInput(text=query_input_text, language_code=language_code)
        param_input = session.QueryParameters(current_page=cur_page)

        print(param_input.current_page)

        request = session.MatchIntentRequest(
            session=session_path,
            query_input=query_input,
            query_params=param_input
        )

        response = self.client.match_intent(request=request)

        return response
