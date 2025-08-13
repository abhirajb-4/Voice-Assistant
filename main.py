import os
import requests
import json
from dotenv import load_dotenv
import speech_recognition
import pyttsx3
from groq import Groq
# Load environment variables
load_dotenv()
groq_api_key =os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=groq_api_key)
# Initialize the Grok API client
# client = OpenAI(
#     api_key=grok_api_key,
#     base_url="https://api.x.ai/",
# )
headers = {
"Authorization": f"Bearer {groq_api_key}",
"Content-Type": "application/json"
}
# Load the JSON file with question-answer pairs
def load_qa_data(json_file_path):
    try:
        with open(json_file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: {json_file_path} not found.")
        return []
    except json.JSONDecodeError:
        print("Error: Invalid JSON format in the file.")
        return []

# Find the most relevant answer from the JSON data using Grok API
def get_relevant_answer(user_query, qa_data):
    if not qa_data:
        return "No question-answer data available."
    print(type(qa_data))
    questions = "\n".join([f"- {item['question']}" for item in qa_data['questions']])
    prompt = f"""
    You are an AI assistant that interacts with the user in a **friendly, human-like way**.  

    The user asked: "{user_query}"

    Here are the available questions and answers:
    {questions}

    Instructions:
    1. Understand the user's query carefully.
    2. Select the **most relevant question** which logically correlates from the provided list.
    3. Respond in a **conversational, helpful tone** as if you were assisting the user in real-time.
    4. If a relevant question is found, provide **its answer in full, naturally phrased**.
    5. If none of the questions are relevant, respond politely:
    "I'm sorry, I couldn't find a relevant answer in the provided data. Could you clarify your question or provide more details?"

    Always aim to make your response **engaging, clear, and human-friendly**, while staying concise and informative.

    """

    try:    

        data = {
            "model": "llama3-8b-8192",
            "messages":[
                {"role": "system", "content": "You are a helpful assistant that matches user queries to predefined questions and returns their answers."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 128,
            "temperature": 0,
            "top_p": 1
            }
        response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data)
        print(response)
        groq_response = response.json()["choices"][0]["message"]["content"]
        print(groq_response)
        # grok_response = response.choices[0].message.content

        # if "I couldn't find a relevant answer" in grok_response:
        #     return grok_response

        # for item in qa_data:
        #     if item["question"].lower() in grok_response.lower():
        #         return item["answer"]
        
        return groq_response  
    except Exception as e:
        return f"Error contacting the Grok API: {str(e)}"

# Main chatbot loop
def getInput():
    print("Recognizing............")
    recognizer = speech_recognition.Recognizer()
    with speech_recognition.Microphone() as mic:
        recognizer.adjust_for_ambient_noise(mic, duration=0.5)
        audio = recognizer.listen(mic)
        text = recognizer.recognize_google(audio)
        text = text.lower()
        print(text)
        return text
def main():
    json_file_path = "db.json"
    qa_data = load_qa_data(json_file_path)
    print(qa_data)
    print (type(qa_data))
    print("Welcome to the Grok-powered Chatbot! Type 'exit' to quit.")
    while True:
        user_input = getInput()
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        
        response = get_relevant_answer(user_input, qa_data)
        language = "en"
    
        engine = pyttsx3.init()
        engine.say(response)
        engine.runAndWait()

if __name__ == "__main__":
    main()
