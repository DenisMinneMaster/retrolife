from app_base_module import AppBaseModule
from app_project import AppProject

class ModuleTest(AppBaseModule):
    DEFAULT_DESCRIPTION = "Loading files from source folder."
    MODULE_ORDER = -1
    MODULE_ENABLED = False

    def execute_treatment(self) -> bool:
        pass
    
    def to_do(self, app_project : AppProject) -> int:
        pass