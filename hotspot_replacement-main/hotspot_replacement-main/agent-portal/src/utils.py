import json
import copy
from src.constants import TEMPLATE_JSON_CONSTANTS



def _modify_dict_to_prompt(data: dict) -> str:
    json_str = json.dumps(data)
    escaped = json_str.replace("{", "{{").replace("}", "}}")
    return escaped

def extract_texttype_prompts(payload):
    result = {}

    data = payload.get("data", {})                                              

    for page in data.get("pages", []):
        page_name = page.get("name", "Unnamed Page")
        prompts = []

        for element in page.get("elements", []):
            if element.get("type") != "text":
                continue

            props = element.get("properties", {})
            text_type = props.get("textType")

            prompt_instruction = TEMPLATE_JSON_CONSTANTS.get(text_type)
            if prompt_instruction:
                prompts.append({
                    "id": element.get("id"),
                    "textType": text_type,
                    "text": prompt_instruction
                })

        result[page_name] = prompts
       
    return _modify_dict_to_prompt(result)

def extract_hotspot_data(payload):
   
    result = {}

    data = payload.get("data", {})

    for page in data.get("pages", []):
        page_name = page.get("name", "Unnamed Page")
        hotspots = []

        for element in page.get("elements", []):
            if element.get("type") != "hotspot":
                continue

            props = element.get("properties", {})
            tooltip_header = props.get("tooltipHeader")
            tooltip_body = props.get("tooltipBody")

            if tooltip_header or tooltip_body:
                hotspots.append({
                    "id": element.get("id"),
                    "tooltipHeader": tooltip_header,
                    "tooltipBody": tooltip_body
                })

        if hotspots:
            result[page_name] = hotspots
    
    return _modify_dict_to_prompt(result)

def extract_buttons_data(payload):
    
    result = {}

    data = payload.get("data", {})

    for page in data.get("pages", []):
        page_name = page.get("name", "Unnamed Page")
        buttons = []

        for element in page.get("elements", []):
            if element.get("type") != "button":
                continue

            props = element.get("properties", {})
            button_id = element.get("id")
            text = props.get("text")
            button_type = props.get("buttonType")
            large_text = props.get("largetext")  

            if text:
                button_info = {
                    "id": button_id,
                    "text": text,
                    "buttonType": button_type
                }
                if large_text is not None:
                    button_info["largetext"] = large_text

                buttons.append(button_info)

        if buttons:
            result[page_name] = buttons

    

    return _modify_dict_to_prompt(result)





def extract_pagewise_images(payload):
    result = {}

    data = payload.get("data", {})

    for page in data.get("pages", []):
        page_name = page.get("name", "Unnamed Page")
        images = []

        for element in page.get("elements", []):
            if element.get("type") != "image":
                continue

            props = element.get("properties", {})

            images.append({
                "id": element.get("id"),
                "src": props.get("src"),
                
            })

        result[page_name] = images
    
    return _modify_dict_to_prompt(result)



def update_text_elements(payload: dict, updates_by_page_name: dict) -> dict:
   
    original_json = payload.get("data", {})
    updated_json = copy.deepcopy(original_json)

    for page in updated_json.get("pages", []):
        page_name = page.get("name")
        updates = updates_by_page_name.get(page_name, [])

        if not updates:
            continue

        for update in updates:
            update_id = update.get("id")
            update_text_type = update.get("textType")
            new_text = update.get("text")

            for element in page.get("elements", []):
                if (
                    element.get("id") == update_id and
                    element.get("type") == "text" and
                    element.get("properties", {}).get("textType") == update_text_type
                ):
                    element["properties"]["text"] = new_text
                    break 

    return {"data": updated_json}


import copy

def update_hotspot_elements(payload: dict, updates_by_page_name: dict) -> dict:
   
    original_json = payload.get("data", {})
    updated_json = copy.deepcopy(original_json)

    for page in updated_json.get("pages", []):
        page_name = page.get("name")
        updates = updates_by_page_name.get(page_name, [])

        if not updates:
            continue

        for update in updates:
            update_id = update.get("id")
            new_tooltip_header = update.get("tooltipHeader")
            new_tooltip_body = update.get("tooltipBody")

            for element in page.get("elements", []):
                if element.get("id") == update_id and element.get("type") == "hotspot":
                    properties = element.setdefault("properties", {})
                    if new_tooltip_header is not None:
                        properties["tooltipHeader"] = new_tooltip_header
                    if new_tooltip_body is not None:
                        properties["tooltipBody"] = new_tooltip_body
                    break

    return {"data": updated_json}

import copy

import copy

def update_buttons_elements(payload: dict, updates_by_page_name: dict) -> dict:
   
    original_json = payload.get("data", {})
    updated_json = copy.deepcopy(original_json)

    for page in updated_json.get("pages", []):
        page_name = page.get("name")
        updates = updates_by_page_name.get(page_name, [])

        if not updates:
            continue

        for update in updates:
            update_id = update.get("id")
            new_text = update.get("text")
            new_large_text = update.get("largetext") 
            for element in page.get("elements", []):
                if element.get("id") == update_id and element.get("type") == "button":
                    properties = element.setdefault("properties", {})
                    if new_text is not None:
                        properties["text"] = new_text
                    if new_large_text is not None:
                        
                        if "largetext" in properties:
                            properties["largetext"] = new_large_text
                    break

    return {"data": updated_json}





from typing import List, Dict, Optional

def properties_to_feature_dict(properties: List[Dict[str, Optional[object]]]) -> Dict[str, List]:
   
    keys = [
        "community_name",
        "overview",
        "features",
        "neighborhood",
        "neighborhood_map_link",
        "school_details",
        "amenities_details",
        "builder_details",
        
    ]
    
    
    feature_dict = {key: [] for key in keys}
    
    
    for prop in properties:
        for key in keys:
            feature_dict[key].append(prop.get(key))
    
    return feature_dict


def extract_all_photos(property_data):
    """
    Given a list of property dictionaries (property_data),
    this function extracts all photo URLs from each property's Photos field 
    and returns them as a single flat list.
    """
    all_photos = []
    
    for prop in property_data:
        if "value" in prop and isinstance(prop["value"], list):
            for listing in prop["value"]:
                photos = listing.get("images", [])
                if isinstance(photos, list):
                    all_photos.extend(photos)
    
    return all_photos

import requests
from google import genai
from google.genai import types





def classify_images_and_collect_results(image_urls, classify_func):
    """
    Given a list of image URLs and a classification function,
    calls the classification function for each image URL,
    parses label and confidence from the output,
    and returns a list of dictionaries with this info.
    """
    results = []
    
    for url in image_urls:
        classification_output = classify_func(url)
        
        label, confidence = None, None
        try:
            parts = classification_output.split(',')
            for part in parts:
                if 'Label:' in part:
                    label = part.split('Label:')[1].strip()
                if 'Confidence:' in part:
                    conf_str = part.split('Confidence:')[1].strip().replace('%', '')
                    confidence = float(conf_str)
        except Exception:
            label = classification_output
            confidence = None
        
        results.append({
            "image_url": url,
            "image_label": label,
            "confidence": confidence
            
        })
    
    return results



import copy
from typing import Dict, Any

def update_image_elements(payload: Dict[str, Any], updates_by_page_name: Dict[str, Any]) -> Dict[str, Any]:
    original_json = payload.get("data", {})
    updated_json = copy.deepcopy(original_json)
    

    for page in updated_json.get("pages", []):
        page_name = page.get("name")
        updates = updates_by_page_name.get(page_name, [])
        
        if not updates:
            continue

        for update in updates:
            update_id = update.get("id")
            new_src = update.get("src")  

          
            for element in page.get("elements", []):
                if element.get("type") == "image" and element.get("id") == update_id:
                    if "properties" not in element:
                        element["properties"] = {}
                    element["properties"]["src"] = new_src
                    
                    break  
    return {"data": updated_json}




import copy

def update_template_from_summarization_response(summarization_response):
    
    template_data = summarization_response['template_data']
    
    page_blocks = summarization_response['response'][-2]  
    image_blocks = summarization_response['response'][-1]

    
    updated_template = copy.deepcopy(template_data)

   
    pages = updated_template['data']['pages']

    
    for page_idx, page in enumerate(pages):
        page_key = f'Page {page_idx+1}'
        text_lookup = {block['id']: block for block in page_blocks.get(page_key, [])}
        img_lookup = {block['id']: block['src'] for block in image_blocks.get(page_key, [])}

        for elem in page['elements']:
            elem_id = elem['id']

            if elem['type'] == 'text' and elem_id in text_lookup:
                text_block = text_lookup[elem_id]
                value = text_block.get('text', "")
               
                
                if text_block.get('textType') == 'list' and isinstance(value, str):
                    value = value.split('\n')
                elem['properties']['text'] = value

            elif elem['type'] == 'image' and elem_id in img_lookup:
                elem['properties']['src'] = img_lookup[elem_id]

    return updated_template





