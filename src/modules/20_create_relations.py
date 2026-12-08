import os
from app_base_module import AppBaseModule
from app_project import AppProject
from person_tools import *
from p_inv_search import *
from person_life import *


class CreateRelations(AppBaseModule):
    DEFAULT_DESCRIPTION = "Creating main computer owner"
    MODULE_ORDER = 20
    MODULE_ENABLED = True
    REQUEST_FILE = "relation_request.txt"
    EMPTY_TEMPLATE = "relation_empty.txt"
    REQUEST_TYPE = "codegenerator"
    BATCH_SIZE = 10

    def execute_treatment(self) -> bool:
        ia_gest = self._app_project.ia_gest # self.ia_gest.send_request(request_type, "presente-toi")
        period_start = str(self._app_project.person_config_file.period_start)
        period_end = str(self._app_project.person_config_file.period_end)
        period = str(period_start) + " - " + str(period_end)
        used_computer = self._app_project.person_config_file.machine_summary()
        empty_template_txt = self._app_project.get_data_file(self.EMPTY_TEMPLATE) 
        main_person_id = self._app_project.relationship_manager.main_person_id   
        main_person = self._app_project.relationship_manager.get_person(main_person_id)
        main_person_dict = main_person.to_dict()
        slots = get_slots(main_person_dict)
        batches = group_slots(slots, max_batch=8)
        print(batches)
        for batch in batches:
            print(batch)
            for slot in batch["slots"]:
                print(slot)

        main_person_description = main_person.get_description(level = DescriptionLevel.STANDARD)
        request_text = self._app_project.get_data_file(self.REQUEST_FILE)
        if ( request_text == None ):
            self.module_write("request file not found")
            return False
        empty_template_txt = self._app_project.get_data_file(self.EMPTY_TEMPLATE)
        if ( empty_template_txt == None ):
            self.module_write("empty template file not found")
            return False

        request_text = request_text.replace("{{PERIOD}}", period)
        request_text = request_text.replace("{{OWNER_DESCRIPTION}}", main_person_description)
        request_text = request_text.replace("{{MACHINE_CONSTRAINTS}}", used_computer)
        request_text = request_text.replace("{{BATCH_SIZE}}", self.BATCH_SIZE)
      


        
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
        exit()
        return True
    
    def to_do(self, app_project : AppProject) -> int:
        return 0