from abc import ABC, abstractmethod
from app_project import AppProject
import importlib
import inspect
import pkgutil

class AppBaseModule(ABC):
    DEFAULT_DESCRIPTION = "Loading files from source folder."
    MODULE_ORDER = -1
    MODULE_ENABLED = False

    def __init__(self):
        self._app_project = None
        self._launch_id = None

    def execute(self, app_project : AppProject, launch_id : str | None = None) -> bool:
        '''
        lauch_id : in case of want to launch more than one time
        '''
        self._app_project = app_project
        self._launch_id = launch_id
        working_module = app_project.get_var("working_module")
        if not ((working_module == None) or (working_module == self.get_module_name())):
            app_project.log_file.write("last phase not completed by " + working_module + " -> exiting module !)")
        status_variable = self.get_status_variable() 
        if launch_id:
            status_variable += "-" + launch_id
        status = app_project.get_var(status_variable)
        if (status == "DONE"):
            app_project.log_file.write(self.get_module_name() + " already done")
            print(self.get_module_name() + " already done")
            return True
        to_do_response = self.to_do(app_project)
        if(to_do_response != 0):
            app_project.log_file.write(self.get_module_name() + " : project is not in the right config.")
            print(self.get_module_name() + " : project is not in the right config.")
            if(to_do_response == 2 ):
                print(self.get_module_name() + " : WARNING to_do responsed with value 2.")
                app_project.log_file.write(self.get_module_name() + " : WARNING to_do responsed with value 2.")
            return False
        app_project.set_var(status_variable, "RUNNING")
        app_project.set_var("working_module", self.get_module_name())
        print("launching module " + self.get_module_name() + " " + self.get_module_description())
        app_project.log_file.write("launching module " + self.get_module_name() + " " + self.get_module_description())
        result = self.execute_treatment()
        if (result == False):
            app_project.set_var(status_variable, "FAILED")
            app_project.log_file.write(self.get_module_name() + " phase failed.")
            print(self.get_module_name() + " phase failed.")
            return result
        app_project.set_var(status_variable, "DONE")
        app_project.set_var("working_module", None)
        app_project.log_file.write(self.get_module_name() + " phase done.")
        print(self.get_module_name() + " phase done.")
        #app_project.set_phase_finished()
        app_project.save_project()
        return result

    @abstractmethod
    def execute_treatment(self) -> bool:
        '''traitement de la phase '''
        pass

    @abstractmethod
    def to_do(self, app_project : AppProject) -> int:
        '''verifie si l'etat du projet permet l'execution du module'''
        '''check if phase has not be done '''
        '''0 todo, 1 done, 2 error'''
        pass

    def module_write(self, text : str, on_log : bool = True, on_screen : bool = True):
        full_text = self.get_module_name() + " : " + text
        if (on_screen):
            print(full_text)
        if (on_log and self._app_project):      
            self._app_project.log_file.write(full_text)

    def get_status_variable(self) -> str :
        return "module_" + self.get_module_name() 

    def get_module_name(self) -> str:
        return self.__class__.__name__
    
    def get_module_description(self) -> str :
        return self.DEFAULT_DESCRIPTION

    def get_module_order(self) -> int:
        return self.MODULE_ORDER

    def is_enabled(self) -> bool:
        return self.MODULE_ENABLED


