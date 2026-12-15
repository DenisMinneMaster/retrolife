import os
import json
from app_base_module import AppBaseModule
from app_project import AppProject
from person_tools import *
from relation_spec import relation_spec_data_get_link_descriptions_for_request_txt, relation_spec_data_get_link_codes_txt
from base_person_relations_validator import *

class CreatePerson(AppBaseModule):
    DEFAULT_DESCRIPTION = "Creating main computer owner"
    MODULE_ORDER = 10
    MODULE_ENABLED = True
    REQUEST_FILE = "request_person_life.txt"
    EMPTY_TEMPLATE = "person_life_empty.txt"
    DEBUG_FILE_NAME = "debug/persontest.txt"
    REQUEST_TYPE = "codegenerator"
    MAX_PASS_COUNT = 10

    def execute_treatment(self) -> bool:
        ia_gest = self._app_project.ia_gest # self.ia_gest.send_request(request_type, "presente-toi")
        period_start = str(self._app_project.person_config_file.period_start)
        period_end = str(self._app_project.person_config_file.period_end)
        additional_instructions = "\n".join(self._app_project.person_config_file.instructions) 
        used_computer = self._app_project.person_config_file.machine_summary()
        request_text = self._app_project.get_data_file(self.REQUEST_FILE)
        relation_spec_list_txt = relation_spec_data_get_link_descriptions_for_request_txt()
        allowed_relation_code_list = relation_spec_data_get_link_codes_txt()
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
        request_text = request_text.replace("{{RELATION_CODES}}", relation_spec_list_txt)
        no_error = False
        pass_count = 0
        while(no_error == False):
            self.module_write("pass : " + str(pass_count))
            no_error = True
            if(self._app_project.get_tmp_var("DEBUG_MODE") == False):
                result = ia_gest.send_request(self.REQUEST_TYPE, request_text)
            else:
                with open(self.DEBUG_FILE_NAME, "r", encoding="utf-8") as f:
                    result = f.read()
            if(self._app_project.get_tmp_var("app_debug_mode_set_files")):
                with open(self.DEBUG_FILE_NAME, "w", encoding="utf-8") as f:
                    f.write(result)
            


            dict_data_person = json.loads(result)
            # dict_data_person = normalize(profile)               # ramène les objets complets à leur ID (voir plus haut)
            dict_data_relations = dict_data_person.pop("invented_persons", [])

            errors, warnings = validate_persons(dict_data_relations, allowed_relation_code_list, period_start=str(period_start), period_end=str(period_end))
            if(errors):
                self.module_write(str(errors))
                no_error = False
            self.module_write("warnings : " + str(warnings))

            dict_data_relations_txt = json.dumps(dict_data_relations, indent=4, ensure_ascii=False)
            dict_data_relations_txt_filename = os.path.join(self._app_project.get_strory_folder(), "relation_source.json")

            try:
                person = parse_person(result)
            except Exception as e:
                self.module_write(str(e))
                no_error = False
            if(person == None):
                print("parsinf failed")
                no_error = False
            pass_count += 1
            if(no_error == False):
                self.module_write("pass failed")
            else:
                break

        with open(dict_data_relations_txt_filename, "w", encoding="utf-8") as f:
            f.write(dict_data_relations_txt)

        full_filename_path = os.path.join(self._app_project.get_strory_folder(), "PERSON_001.json")     
        print("save as " + str(full_filename_path))

        person.savefile(full_filename_path)
        person.person_id = "PERSON_001"
        self._app_project.relationship_manager.add_person(person)
        self._app_project.relationship_manager.main_person_id = person.person_id
        return True
    
    def to_do(self, app_project : AppProject) -> int:
        return 0