
import re

from langchain_core.prompts import PromptTemplate
from langchain_google_genai import GoogleGenerativeAI
from src.graph_file.prompts import FINAL_CATALOGUE_TEXT_GENERATION_TEMPLATE, FINAL_OLLAMA_TEMPLATE,FINAL_CATALOGUE_IMAGE_GENERATION_TEMPLATE, FINAL_CATALOGUE_HOTSPOT_TEXT_GENERATION_TEMPLATE, FINAL_CATALOGUE_BUTTON_TEXT_GENERATION_TEMPLATE
from src.graph_file.states import PropertyDataState
from langchain_core.output_parsers import JsonOutputParser
from langchain_ollama import OllamaLLM
from src.utils import extract_texttype_prompts, extract_pagewise_images, extract_hotspot_data, extract_buttons_data
import faiss
import requests
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import re



faiss.IndexHNSW  



load_dotenv()



api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY environment variable not set")



client = genai.Client(api_key='AIzaSyCuotXO-81KJKhl-k9Q06Pqr3A0jg4MrDo')


def process_property_data(state: PropertyDataState):
    print("PROCESSING PROPERTY DATA.")
    llm = GoogleGenerativeAI(model="gemini-2.5-flash", api_key="AIzaSyCuotXO-81KJKhl-k9Q06Pqr3A0jg4MrDo")
    state['text_json'] = extract_texttype_prompts(state['template_data'])
    print('Txt JSON extracted:', state['text_json'])
    
    prompt = PromptTemplate(template=FINAL_CATALOGUE_TEXT_GENERATION_TEMPLATE.format(**state))
    chain = prompt | llm | JsonOutputParser()

    response = chain.invoke(state)
    
    return {"response": [response]}


def process_hotspot_data(state: PropertyDataState):
   
    llm = GoogleGenerativeAI(model="gemini-2.5-flash", api_key="AIzaSyCuotXO-81KJKhl-k9Q06Pqr3A0jg4MrDo")
    state['hotspot_json'] = extract_hotspot_data(state['template_data'])
   
    prompt_text = FINAL_CATALOGUE_HOTSPOT_TEXT_GENERATION_TEMPLATE

   
    
    prompt = PromptTemplate(template=prompt_text)
    
    chain = prompt | llm | JsonOutputParser()

    response = chain.invoke(state)
   
    state["hotspot_json"] = response
    
    return {"response": [response]}



def process_buttons_data(state: PropertyDataState):
   
    llm = GoogleGenerativeAI(model="gemini-2.5-flash", api_key="AIzaSyCuotXO-81KJKhl-k9Q06Pqr3A0jg4MrDo")
    state['button_json'] = extract_buttons_data(state['template_data'])
    print('Buttons JSON extracted:', state['button_json'])
    
    prompt_text = FINAL_CATALOGUE_BUTTON_TEXT_GENERATION_TEMPLATE

    
    prompt = PromptTemplate(template=prompt_text)
    
    chain = prompt | llm | JsonOutputParser()

    response = chain.invoke(state)
   
    state["button_json"] = response
    
    return {"response": [response]}
    
    
    


def classify_and_prepare_image_data(state: PropertyDataState):
    
    image_urls = state.get('image_urls')
    if not image_urls:
        property_images = state['property_data'].get("images", [])
        image_urls = [url for url in property_images if url]

    if not image_urls:
        raise ValueError("No image URLs provided in the state.")

    

    classified_images = classify_images_and_collect_results(image_urls, classify_real_estate_image_url)

   

   
    
    return {"classified_images": classified_images}


def assign_images_to_template(state: PropertyDataState):
    

    llm = GoogleGenerativeAI(model="gemini-2.5-flash", api_key="AIzaSyCuotXO-81KJKhl-k9Q06Pqr3A0jg4MrDo")

    

   
    pagewise_images = extract_pagewise_images(state['template_data'])
    state['image_json'] = pagewise_images
    
    # Required by template but should be an empty string initially
    required_json_structure = """
    {
      "page_images": [
        {
          "page": "<page_name_or_section>",
          "image_slots": [
            {
              "slot": "<slot_identifier>",
              "selected_image": {
                "url": "<image_url>",
                "description": "<image_description>"
              }
            }
          ]
        }
      ]
    }
    """
    
    prompt_text = FINAL_CATALOGUE_IMAGE_GENERATION_TEMPLATE

   
    prompt = PromptTemplate(template=prompt_text)
    chain = prompt | llm | JsonOutputParser()
    response = chain.invoke(state)
   
    state['image_json'] = response

    print('\n\n\n I am Image JSON:', state['image_json'])

   
    
    
    return {"response": [response]}






import json
from google import genai
from google.genai import types
import requests
import time



def classify_real_estate_image_url(image_url):
   
    try:
        
        response = requests.get(image_url)
        response.raise_for_status()
        image_bytes = response.content

       
        contents = [
            types.Part.from_bytes(data=image_bytes, mime_type='image/jpeg'),
            """You are a real estate image classifier.

Respond ONLY with a JSON object in the exact format below, with no additional text or formatting:

{
  "label": "<CategoryName>",
  "image_description": "<Description of the image>",
  "confidence": <ConfidenceScoreBetween0And1>
}

The confidence score should be a decimal number between 0 and 1.
The image description should be a concise summary of the image content in 10 to 15 words.

Do NOT include markdown, explanations, or any other text."""
        ]

        result = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents
        )

       
        return result.text

    except Exception as e:
        print(f"Error classifying image {image_url}: {e}")
        return ""

def classify_images_and_collect_results(image_urls, classify_func):
    
    image_results = []

    for url in image_urls:
        start_time = time.time()

        classification_output = classify_func(url).strip()

        label, confidence, image_description = None, None, None

        try:
            parsed = json.loads(classification_output)
            label = parsed.get("label")
            image_description = parsed.get("image_description")
            confidence = parsed.get("confidence")

           
            if confidence is not None:
                confidence = float(confidence)
                if confidence < 0 or confidence > 1:
                    print(f"Warning: Confidence {confidence} out of expected range (0 to 1).")
        except Exception as e:
            print(f"Warning: Failed to parse JSON for {url}: {e}")
            label = None
            confidence = None

        end_time = time.time()
        time_taken = end_time - start_time

        image_results.append({
            "image_url": url,
            "image_label": label,
            "confidence": confidence,
            "image_description": image_description
        })

        

    
    return image_results

