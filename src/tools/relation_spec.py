from relation_spec_data import *

def get_link_descriptions():
    return [
        {"code": code, "description": info["desc"]}
        for code, info in LINK_REGISTRY.items()
    ]

def relation_spec_data_get_link_descriptions_for_request_txt() -> str:
    items = get_link_descriptions()
    result = ""
    for item in items:
        result += str(item["code"]) + " : " + str(item["description"]) + str("\n")
    return result    


def relation_spec_data_get_link_codes_txt() -> str:
    items = get_link_descriptions()
    result = []
    for item in items:
        result.append(str(item["code"]))
    return result    
