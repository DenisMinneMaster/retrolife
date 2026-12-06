import os
from app_base_module import AppBaseModule
from app_project import AppProject
from person_tools import *

class CreatePerson(AppBaseModule):
    DEFAULT_DESCRIPTION = "Creating main computer owner"
    MODULE_ORDER = 10
    MODULE_ENABLED = True
    REQUEST_FILE = "request_person_life.txt"
    EMPTY_TEMPLATE = "person_life_empty.txt"
    REQUEST_TYPE = "codegenerator"

    def execute_treatment(self) -> bool:
        ia_gest = self._app_project.ia_gest # self.ia_gest.send_request(request_type, "presente-toi")
        period_start = str(self._app_project.person_config_file.period_start)
        period_end = str(self._app_project.person_config_file.period_end)
        additional_instructions = "\n".join(self._app_project.person_config_file.instructions) 
        used_computer = self._app_project.person_config_file.machine_summary()
        request_text = self._app_project.get_data_file(self.REQUEST_FILE)
        if ( request_text == None ):
            self.module_write("request file not found")
            return False
        empty_template_txt = self._app_project.get_data_file(self.EMPTY_TEMPLATE)
        if ( empty_template_txt == None ):
            self.module_write("empty template file not found")
            return False
        request_text = request_text.replace("{{PERSONLIFE_JSON_SCHEMA}}", empty_template_txt)
        request_text = request_text.replace("{{PERSON_INFORMATION}}", self._app_project.person_file)
        request_text = request_text.replace("{{PROJECT_CONTEXT}}", "")
        request_text = request_text.replace("{{PERIOD_START}}", period_start)
        request_text = request_text.replace("{{PERIOD_END}}", period_end)
        request_text = request_text.replace("{{ADDITIONAL_INSTRUCTIONS}}", additional_instructions)
        request_text = request_text.replace("{{USED_COMPUTER}}", used_computer)
        result = ia_gest.send_request(self.REQUEST_TYPE, request_text)
        #with open("persontest.txt", "a", encoding="utf-8") as f:
        #    f.write(result)
        #with open("fathertest1.json", "r", encoding="utf-8") as f:
        #    result = f.read()
        person = parse_person(result)
        if(person == None):
            print("parsinf failed")
        full_filename_path = os.path.join(self._app_project.get_strory_folder(), "PERSON_001.json")     
        print("save as " + str(full_filename_path))
        person.savefile(full_filename_path)
        person.person_id = "PERSON_001"
        self._app_project.relationship_manager.add_person(person)
        self._app_project.relationship_manager.main_person_id = person.person_id
        return True
    
    def to_do(self, app_project : AppProject) -> int:
        return 0