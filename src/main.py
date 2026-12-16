import importlib
import inspect
import pkgutil
import sys
import os
from pathlib import Path

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, os.path.join(str(project_root), "modules"))
sys.path.insert(0, os.path.join(str(project_root), "models"))
sys.path.insert(0, os.path.join(str(project_root), "tools"))
sys.path.insert(0, os.path.join(str(project_root), "ia"))

from app_project import AppProject
from app_base_module import AppBaseModule
from config import Config

APP_VERSION = "0.2.0.0"
APP_NAME = "retrolife"
APP_DATA_FOLDER = "data"
APP_CONFIG_FILE = "config.ini"


def load_all_modules():
    '''
    recherche tous les modulmes de traitement et les ordonne pour leur exécution
    '''
    modules_path = project_root / "modules"
    loaded_modules = []
    for _, module_name, _ in pkgutil.iter_modules([str(modules_path)]):
        # Ne pas charger la classe mere
        if module_name == "app_base_module":
            continue
        # Import dynamique
        imported_module = importlib.import_module(module_name)
        # Recherche des classes heritant de BaseLoadModule
        for _, cls in inspect.getmembers(imported_module, inspect.isclass):
            if (issubclass(cls, AppBaseModule) and cls is not AppBaseModule and cls.__module__ == imported_module.__name__):
                loaded_modules.append(cls())
    # Tri selon l'ordre d'execution
    loaded_modules.sort(key=lambda module: module.get_module_order())
    result = []
    for module in loaded_modules:
        if(module.is_enabled() == True):
            result.append(module)
    return result


parameters = {}
parameters["quiet"] = "False"
parameters["CONFIG_FILE"] = APP_CONFIG_FILE
parameters["DEBUG_MODE"] = "True" # set back to False
parameters["DEBUG_MODE_SET_FILES"] = "False" # set back to False
for arg in sys.argv[1:]:
    if "=" in arg:
        clef, valeur = arg.split("=", 1)
        parameters[clef] = valeur
    if arg =="DEBUG_MODE":
        parameters["DEBUG_MODE"] = "True"
    if arg =="DEBUG_MODE_SET_FILES":
        parameters["DEBUG_MODE_SET_FILES"] = "True"
#    if arg =="DROP_LAST_PHASE":
#        parameters["DROP_LAST_PHASE"] = "True"    
#
#    if arg =="CLEAN_LAST_PHASE":
#        parameters["CLEAN_LAST_PHASE"] = "True"  

parameters["project"] = "fathertest"
if("project" not in parameters):
    print("------------------------------------------------------------")
    print("Project param is not set!")
    print("test  : test mode.  does not ask to IA ")
    print("quiet : quiet mode")
    print("CONFIG_FILE : set other config file name")
    print("")
    exit()

config = Config(parameters["CONFIG_FILE"])

modules_list = load_all_modules()

project = AppProject()
project.log_file.write(APP_NAME + " - v " + APP_VERSION)
project.log_file.write("parameters : ")
project.log_file.write(str(parameters))
project.set_tmp_var("app_data_folder", APP_DATA_FOLDER)
project.set_tmp_var("app_run_params", parameters)
project.set_tmp_var("app_quiet_mode", parameters["quiet"])
project.set_tmp_var("app_debug_mode", False)
if(parameters["DEBUG_MODE"] == "True"):
    project.set_tmp_var("app_debug_mode", True)

project.set_tmp_var("app_debug_mode_set_files", False)
if(((parameters["DEBUG_MODE_SET_FILES"] == "True")) and (project.get_tmp_var("app_debug_mode") == False)):
    project.set_tmp_var("app_debug_mode_set_files", True)

project.set_tmp_var("config_file", config)

#project.test_ia("codegenerator")

print("project : " + str(parameters["project"]))
if not (("quiet" in parameters) and (parameters["quiet"] == "True")):
    if (project.project_exist(parameters["project"]) == False):
        reponse = input("project named " + parameters["project"] + " does not exist. create? ")
        if reponse.lower() != "y":
            print("Aborting...")
            exit()
        project.create_project(parameters["project"])    
        exit()

for module in modules_list:
    module_txt = str(module.get_module_order()) + "-" + module.get_module_name() + module.get_module_name() 
    print("found module " + module_txt)   
    project.log_file.write("found module " + module_txt)

print("loading project " + parameters["project"] + "...")
project.load_project(parameters["project"])

print("project loaded.  Starting modules...")
for module in modules_list:
    module_txt = str(module.get_module_order()) + "-" + module.get_module_name() + module.get_module_name() 
    to_do = module.to_do(project)
    if(to_do == 0):
        print("run module " + module_txt)
        project.log_file.write("run module " + module_txt)        
        module.execute(project)
        project.save_project(module.get_module_name())
        print("done module " + module_txt)
        project.log_file.write("done module " + module_txt)
    else:
        if(to_do == 1):
            print(module_txt + " skipped")
            project.log_file.write(module_txt + " skipped")
        else:
            print(module_txt + " responded with state " + str(to_do) + " -> Stopping")
            project.log_file.write(module_txt + " responded with state " + str(to_do) + " -> Stopping")
            exit()
