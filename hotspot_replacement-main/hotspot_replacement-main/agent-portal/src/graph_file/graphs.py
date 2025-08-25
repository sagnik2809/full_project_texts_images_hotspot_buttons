from langgraph.graph import StateGraph, START, END
from src.graph_file.states import PropertyDataState
from src.graph_file.nodes import process_property_data, classify_and_prepare_image_data, assign_images_to_template, process_hotspot_data, process_buttons_data    

summarization = StateGraph(PropertyDataState)

print("PROCESSING SUMMARIZATION GRAPH.")

summarization = StateGraph(PropertyDataState)

summarization.add_node("process_property_data", process_property_data)
summarization.add_node("classify_images", classify_and_prepare_image_data)
summarization.add_node("assign_images", assign_images_to_template)
summarization.add_node("process_hotspot_data", process_hotspot_data)

summarization.add_node("process_buttons_data", process_buttons_data)


summarization.add_edge(START, "process_property_data")
summarization.add_edge("process_property_data", "classify_images")
summarization.add_edge("classify_images", "assign_images")

summarization.add_edge("assign_images", "process_hotspot_data")

summarization.add_edge("process_hotspot_data", "process_buttons_data")
summarization.add_edge("process_buttons_data", END)

summarization_app = summarization.compile()

