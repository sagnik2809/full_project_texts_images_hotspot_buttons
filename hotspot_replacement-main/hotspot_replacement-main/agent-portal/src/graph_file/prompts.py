PROPERTY_DATA_TEMPLATE = """
You are an expert in real estate content summarization.
Your task is to analyze and summarize the provided real estate content for use in a property catalogue.
The catalogue will include images and features of the property, and your summary will provide a compelling and informative description to add value to the listing.

Here is the real estate content:
Name of the property: {community_name}
Overview of the property: {overview}
Features of the property: {features}
Neighborhood: {neighborhood}
School details near the property: {school_details}
Amenities offered by the property: {amenities_details}
Builder details who built the property: {builder_details}

Strictly follow the output structure given below:
{{{{"overview": "<Concise and attractive overview of the property in 50 words>", "neighborhood": "<Description of the surrounding area or neighborhood in 50 words>", "property_specifications": "<Key property features and specifications in 50 words>"}}}}

Output only a valid JSON object.
You must not include any Markdown formatting (no backticks or language tags).
You must not add any explanations or comments.
Focus on making the summary concise, appealing, and informative.
Return only a raw JSON array of strings. You must not wrap it in any text.
"""

OLLAMA_TEMPLATE = """
<|begin_of_text|><|start_header_id|>system<|end_header_id|>
{PROPERTY_PROMPT}
<|eot_id|>
<|start_header_id|>assistant<|end_header_id|>
"""
FINAL_OLLAMA_TEMPLATE = OLLAMA_TEMPLATE.format(PROPERTY_PROMPT=PROPERTY_DATA_TEMPLATE)


FACTS_FOR_PROPERTY_DATA = """
Community: {property_data[community_name]}
Overview: {property_data[overview]}
Features: {property_data[features]}
Neighborhood: {property_data[neighborhood]}
School Info: {property_data[school_details]}
Builder: {property_data[builder_details]}
Text Prompts: {text_json}
"""

REQUIRED_JSON_STRUCTURE = """
{text_json}
"""

CATALOGUE_TEXT_GENERATION_TEMPLATE = """
You are an expert in creating the content of real estate property catalogues.
Your task is to pick important and relatable information from the property data given below.

The catalogue could be single or several pages long and each page might or might not contain a text box. You must make sure that for each text box the generated content is different and meaningful.

You will be provided with property data and the format in which the final text content for each page is required.

These are the facts for property data:
{FACTS_FOR_PROPERTY_DATA}

Strictly follow the output structure given below:
{REQUIRED_JSON_STRUCTURE}

Output only a valid JSON object.
You must not include any Markdown formatting (no backticks or language tags).
You must not add any explanations or comments.
Focus on making the summary concise, appealing, and informative.
Return only a raw JSON array of strings. You must not wrap it in any text.
"""

FINAL_CATALOGUE_TEXT_GENERATION_TEMPLATE = CATALOGUE_TEXT_GENERATION_TEMPLATE.format(
    FACTS_FOR_PROPERTY_DATA=FACTS_FOR_PROPERTY_DATA,
    REQUIRED_JSON_STRUCTURE=REQUIRED_JSON_STRUCTURE
)

FACTS_FOR_PROPERTY_IMAGES = """
Images: {classified_images}
"""

REQUIRED_IMAGE_JSON_STRUCTURE = """
{image_json}
"""

CATALOGUE_IMAGE_SELECTION_TEMPLATE = """
Image Selection Instructions:
You are given a list of property images with URLs and descriptive text.

{FACTS_FOR_PROPERTY_IMAGES}

Current page image slot assignments:
{REQUIRED_IMAGE_JSON_STRUCTURE}

Instructions:
- For every image slot in the "image_json", select the best matching image from the above 'Images' based on the image description.
- Replace ONLY the "src" URL value in each image slot with the most relevant image's "image_url".
- Do NOT modify any IDs or the JSON structure. Do NOT add or remove any keys, slots, or pages.
- Return ONLY the updated JSON object (identical to the input structure, except for replaced "src" URLs).

Output only a valid JSON object.
Do not include any Markdown formatting, explanations, or comments.
Return only a raw JSON object.

Example output:
{{{{
  "Page 1": [
    {{{{
      "id": "<capture the id from the input as given>",
      "src": "<replace with the best matching image URL>"
    }}}}
  ]
}}}}
strictly follow the output structure given above.
"""


FINAL_CATALOGUE_IMAGE_GENERATION_TEMPLATE = CATALOGUE_IMAGE_SELECTION_TEMPLATE.format(
    FACTS_FOR_PROPERTY_IMAGES=FACTS_FOR_PROPERTY_IMAGES,
    REQUIRED_IMAGE_JSON_STRUCTURE=REQUIRED_IMAGE_JSON_STRUCTURE
)





FACTS_FOR_HOTSPOT_DATA = """
Hotspots: {hotspot_json}
"""

CATALOGUE_HOTSPOT_TEXT_GENERATION_TEMPLATE = """
Tooltip Text Generation Instructions:
You are given a list of hotspots on property catalogue pages. Each hotspot includes a tooltip header and tooltip body describing a feature or action.

{FACTS_FOR_HOTSPOT_DATA}

Instructions:
- For each hotspot in the input JSON, write a concise, engaging, and clear tooltip text that best summarizes or expands on the combined meaning of the tooltipHeader and tooltipBody.
- Keep the tone professional yet friendly, suitable for real estate catalogues or digital brochures.
- Preserve the "id" of each hotspot in the output.
- Return a JSON object with the same structure but with an added or replaced "generated_tooltip" field containing the improved tooltip text for each hotspot.
- Return ONLY the JSON object—no explanations, comments, or markdown formatting.

Strictly follow the output structure illustrated below.

Example output:
{{{{
  "Page 1": [
    {{{{
      "id": "<retain the hotspot id>",
      "tooltipHeader": "<this is the enhanced, user-friendly tooltip text generated by you based on the tooltipHeader>",
      "tooltipBody": "<this is the enhanced, user-friendly tooltip text generated by you based on the tooltipBody. You must generate larger text but different content than tooltipHeader>"
    }}}}
  ],
  "Page 2": [
    "id": "<retain the hotspot id>",
      "tooltipHeader": "<this is the enhanced, user-friendly tooltip text generated by you based on the tooltipHeader>",
      "tooltipBody": "<this is the enhanced, user-friendly tooltip text generated by you based on the tooltipBody>"
  ]
}}}}
"""

FINAL_CATALOGUE_HOTSPOT_TEXT_GENERATION_TEMPLATE = CATALOGUE_HOTSPOT_TEXT_GENERATION_TEMPLATE.format(
    FACTS_FOR_HOTSPOT_DATA=FACTS_FOR_HOTSPOT_DATA
)







FACTS_FOR_BUTTON_DATA = """
Buttons: {button_json}
"""

CATALOGUE_BUTTON_TEXT_GENERATION_TEMPLATE = """
Button Text Generation Instructions:
You are given a list of buttons on property catalogue pages. Each button may have associated fields such as text, largetext, buttonType, and action describing its purpose or functionality.

{FACTS_FOR_BUTTON_DATA}

Instructions:
- For each button in the input JSON, generate a **single word** for the button's visible text (`text`) that best represents the user intent or expected action based on its buttonType and context.
- If the button has a largetext field or context for extended description, generate a concise, friendly description of **15 to 20 words** for the `largeText`.
- If no largetext content or context is present, do not include the `largetext` field in the output.
- Keep the tone approachable and professional, suitable for real estate catalogs or digital brochures.
- Preserve the "id" of each button in the output.
- Return a JSON object with the same structure but with replaced or added `"text"` and optionally `"largetext"` fields reflecting your generated content.
- Return ONLY the JSON object—no explanations, comments, or markdown formatting.
- Each page may have multiple buttons; generate text for each button independently based on its type and context.

Strictly follow the output structure illustrated below.

Example output:
{{{{
  "Page 1": [
    {{{{
      "id": "<retain the button id>",
      "text": "<single word button text. Make this word creative but not same to the buttonType>",
      "largetext": "<15 to 20 words descriptive text given its type and context mainly based on buttonType. This field may or maynot be present. If this field is not  present, strictly fill this field with a None.>"
    }}}}
  ],
  "Page 2": [
    {{{{
      "id": "<retain the button id>",
      "text": "<single word button text. Make this word creative but not same to the buttonType>"
      "largetext": "<15 to 20 words descriptive text given its type and context mainly based on buttonType. This field may or maynot be present. If not present don't do anything.>"
    }}}}
  ]
}}}}
"""

FINAL_CATALOGUE_BUTTON_TEXT_GENERATION_TEMPLATE = CATALOGUE_BUTTON_TEXT_GENERATION_TEMPLATE.format(
    FACTS_FOR_BUTTON_DATA=FACTS_FOR_BUTTON_DATA
)
