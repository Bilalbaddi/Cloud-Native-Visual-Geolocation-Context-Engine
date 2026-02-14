import os
import base64
import requests

class TravelLocationDetector:

    def __init__(self):
        # Ensure you have your API Key set in your environment variables
        self.api_key = os.getenv("GROQ_API_KEY") 
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        # You can keep the model or switch to "llama-3.2-11b-vision-preview" if available for better image handling
        self.model = "meta-llama/llama-4-maverick-17b-128e-instruct" 

    def identify(self, image_bytes):
        encoded_image = base64.b64encode(image_bytes).decode()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # UPDATED PROMPT: Asks for clean text format instead of JSON for easy reading
        prompt_text = """You are a world-class Travel Intelligence AI.
Analyze the provided video frame/image to identify the location.

If known, respond in this EXACT format:

- **Official Name**: [Name of the specific spot]
- **City/Region**: [City or District]
- **Country**: [Country Name]
- **Primary Vibe**: [e.g., Adventure, Romantic, Nightlife]
- **Best Time to Visit**: [e.g., Sunset, Morning, October-March]
- **Famous For**: [Key reason tourists visit]
- **Estimated Entry Fee**: [Free / Low / High]

If the specific location is unknown but the country is guessable, provide the Country and Region with generic details.
If completely unknown, return "Unknown".
"""

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt_text
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{encoded_image}"
                            }
                        }
                    ]
                }
            ],
            "temperature": 0.3,
            "max_tokens": 1024
        }

        response = requests.post(self.api_url, headers=headers, json=payload)

        if response.status_code == 200:
            result = response.json()['choices'][0]['message']['content']
            
            # Extract the location name using the new helper function
            location_name = self.extract_location_name(result)
            
            return result, location_name

        return "Error: " + str(response.status_code), "Unknown"


    def extract_location_name(self, content):
        """
        Parses the text output to find the Official Name.
        """
        for line in content.splitlines():
            # Looks for the bolded key defined in the prompt
            if "- **Official Name**:" in line:
                # Splits by the first colon and takes the second part
                return line.split(":", 1)[1].strip()
        
        return "Unknown Location"

# --- Usage Example ---
# detector = TravelLocationDetector()
# with open("test_image.jpg", "rb") as img_file:
#     full_details, name = detector.identify(img_file.read())
#     print(f"Detected Place: {name}")
#     print("\n--- Full Details ---\n")
#     print(full_details)