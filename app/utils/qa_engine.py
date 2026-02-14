import os
import requests

class QAEngine:

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model  = "openai/gpt-oss-120b"

    def ask_about_celebrity(self,name,question):
        headers = {
            "Authorization" : f"Bearer {self.api_key}",
            "Content-Type" : "application/json"
        }

        prompt = f"""
                    You are an expert Local Travel Guide and Historian. 
                    You are currently providing information about: "{name}".

                    Your goal is to answer the user's travel-related questions concisely, accurately, and practically.

                    Guidelines:
                    1. Focus on facts relevant to a tourist (history, tickets, best time to visit, safety, etc.).
                    2. Keep the answer short (under 3-4 sentences) unless the user asks for a detailed itinerary.
                    3. If the question is not related to "{name}" or travel, politely bring the topic back to the location.

                    User's Question: {question}

                    Answer:
                    """
        
        payload  = {
            "model" : self.model,
            "messages" : [{"role" : "user" , "content" : prompt}],
            "temperature" :  0.5,
            "max_tokens" : 512
        }

        response = requests.post(self.api_url , headers=headers , json=payload)

        if response.status_code==200:
            return response.json()['choices'][0]['message']['content']
        
        return "Sorry I couldn't find the answer"