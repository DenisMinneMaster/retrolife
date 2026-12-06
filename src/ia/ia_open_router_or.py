from ia_bot import IaBot
from ia_open_router import IaOpenRouter

class IaOpenRouterOR(IaOpenRouter):
    def __init__(self, app_project, id, ini_section):
        super().__init__(app_project, id, ini_section, "openrouter")
        #super().setIaType("openrouter")
        super().set_model("openrouter/free")


