from person_life import *
import json

def parse_person(text_json_data : str) -> PersonLife| None:
    result = PersonLife()
    dict_data = json.loads(text_json_data)
    result.load_from_dict(dict_data)
    return result

def validate_person_json_txt(text_json_data : str) -> bool:
    return True