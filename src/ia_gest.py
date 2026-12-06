from __future__ import annotations
from typing import TYPE_CHECKING
from config import Config
from pathlib import Path
from log_file import LogFile
# from request_history import RequestHistory
#from ia_gemini_or import IaGeminiOR
#from ia_chatgpt_or import IaChatGPTOR 
#from ia_claude_or import IaClaudeOR
#from ia_gemini import IaGemini
from ia_open_router_or import IaOpenRouterOR
from ia_ollama import IaOllama
from time import sleep

if TYPE_CHECKING:
    from app_project import AppProject

class IaGest():
    def __init__(self, app_project : AppProject): #, config_file : Config, phase : int
        self._app_project = app_project
        self._default_wait_time = 300
        self._default_small_wait_time = 90
        self._default_max_tries = 5
        #self.projectFolder = projectFolder
        self._config_file = app_project.config #app_project.get_tmp_var("config_file")
        #self.logFile = logFile
        #self._request_history = None
        self._last_used_ia = None
        self._ia_type_list = []
        self.phase = -1
        self.ia_gest : IaGest | None = None
        self.test_mode = False
        self.load_ia_list()
        self.ia_action = self.load_type_action()
        
        #self.codeGenerator = config_file.get_config_variable("main", "codeGenerator", None)


    def load_ia_list(self):
        config_file = self._config_file # self._app_project.get_tmp_var("config_file")
        section_list = config_file.get_config_section_list()
        # self._app_project.set_tmp_var("request_history", self._request_history)
        for section_item in section_list:
            if(section_item[:3] == "ia-"):
                new_ia = {}
                new_ia["section"] = section_item
                new_ia["name"] = config_file.get_config_variable(section_item, "name", None)
                new_ia["smallWaitTime"] = int(config_file.get_config_variable(section_item, "smallWaitTime", self._default_small_wait_time))
                new_ia["maxTries"] = int(config_file.get_config_variable(section_item, "maxTries", self._default_max_tries))
                new_ia["waitTime"] = int(config_file.get_config_variable(section_item, "waitTime", self._default_wait_time))
                new_ia["itemCount"] = int(config_file.get_config_variable(section_item, "count", 0))
                new_ia["itemNum"] = 0
                new_ia["iaList"] = []
                
                #print("new_ia[name] :" + new_ia["name"])
                ia = None
                for id in range(new_ia["itemCount"]):
                    match new_ia["name"]:
                        case "ia-ollama":
                            ia = IaOllama(self._app_project, id, section_item)
                        case "openrouter-or":
                            ia = IaOpenRouterOR(self._app_project, id, section_item)
                        case _:
                            self._app_project.log_file.write("unknow ia : " + str(new_ia["name"]))
                            print("Unknow ia : " + str(new_ia["name"]))
                            exit()
                    new_ia["iaList"].append(ia)
                self._ia_type_list.append(new_ia)

    def load_type_action(self):
        return self._config_file.get_config_key_list( "ia_action").copy()

    #def setPhase(self, phase : int):
    #    self._phase = phase
    #    for ia_type_item in self._ia_type_list:
    #        for ia_item in  ia_type_item["iaList"]:
    #            ia_item.set_phase(phase)

    def send_request(self, type_request, request, context = ""):
        print(self.ia_action)
        if(not type_request in self.ia_action):
            self.app_project.log_file.write("ERROR : Unknow type request : " + str(type_request))
            print("ERROR : Unknow type request : " + str(type_request))
            return ""
        usedia = self.ia_action[type_request]
        used_ia_type = None
        for ia_type in self._ia_type_list :
            if(ia_type["name"] == usedia):
                used_ia_type = ia_type
        if (used_ia_type == None):
            self.app_project.log_file.write("ERROR : Unknow type request : " + str(type_request))
            print("ERROR : Unknow type request : " + str(type_request))
            return ""
        ia = used_ia_type["iaList"][used_ia_type["itemNum"]]
        self._last_used_ia = ia
        used_ia_type["itemNum"] = used_ia_type["itemNum"] + 1
        if(used_ia_type["itemNum"] >= used_ia_type["itemCount"]):
            used_ia_type["itemNum"] = 0
        print("requesting...")    
        result = ia.send_request(request, context)
        print("ai responded") 
        print ("response is : ")
        print (result)
        return result

    def clear_the_request(self, request, context = ""):    
        if(self._last_used_ia):
            self._last_used_ia.clear_the_request(request, context)
            
    def ia_sleep(self, num_tries):
        val = self._last_used_ia.get_ia_sleep_time(num_tries)    
        self.app_project.log_file.write("Wait : " + str(val) + " num_tries : " + str(num_tries))
        print("Wait : " + str(val) + " num_tries : " + str(num_tries))
        sleep(val)

    @property
    def phase(self) -> int:
        return self._phase

    @phase.setter
    def phase(self, value: int) -> None:
        self._phase = value

    @property
    def test_mode(self) -> bool:
        return self._test_mode

    @test_mode.setter
    def test_mode(self, value: bool) -> None:
        self._test_mode = value

    @property
    def ia_gest(self) -> IaGest:
        return self._ia_gest

    @ia_gest.setter
    def ia_gest(self, value: IaGest) -> None:
        self._ia_gest = value        