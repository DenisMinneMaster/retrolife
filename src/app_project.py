import os
from log_file import LogFile
from models.person_life import *
from models.relationship_manager import RelationshipManager
from models.relationship import Relationship
from ia_gest import IaGest
from config import Config
from machine_config import *
import shutil
class AppProject():

    PROJECT_FOLDER = ["..", "project"]
    BACKUP_FOLDER = "backup"
    LOG_FOLDER = "log"
    STORY_FOLDER = "story"
    TARGET_FOLDER = "target"
    PERSON_FILE = "PERSON.TXT"
    PERSON_CONFIG_FILE = "CONFIG.JSON"
    RELATION_FILE = "relations.json"
    CONFIG_FILE = "config.ini"
    APP_DATA_FOLDER = "data"

    def __init__(self):
        self.project_name : str | None = None
        self.project_folder : str | None = None
        self.project_status_file_name : str | None = None
        self.status : str = ""
        self.relationship_manager_filename = ""
        self.relationship_manager : RelationshipManager | None = None
        self._relations = None
        self.owner_id = ""
        self.relations = None
        self.person_file : str = ""
        self.person_config_file : MachineConfig | None = ""
        #self.person_life_list = None
        self._project_vars : list = {}
        self._tmp_vars = {}
        self._log_file : LogFile = LogFile()
        self.config : Config | None = None
        self.ia_gest : IaGest | None = None
        self.load_ia_config()
        self.load_relations()


    def save_project(self, file_path: str | None = None) -> str:
        """Sauvegarde les donnees du projet dans un fichier JSON."""
        if file_path is None:
            if not self.project_folder:
                raise ValueError("Le dossier du projet n'est pas defini.")
            file_path = os.path.join(self.project_folder,self.project_status_file_name)

        data = {
            "status": self.status,
            "relationship_manager_filename": self.relationship_manager_filename,
            "owner_id": self.owner_id,
            #"person_life_list": self.person_life_list,
            "project_vars": self._project_vars
        }
        # os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False) 

        if (self.relationship_manager_filename != None):
            if(self.relationship_manager_filename != ""):
                full_filename = relationship_manager_filename_to_load = os.path.join(self.project_folder, self.STORY_FOLDER, self.relationship_manager_filename)
                self.relationship_manager.save_file(full_filename)

        return file_path

    def load_project(self, project_name: str) -> bool:
        """Charge les donnees d'un fichier JSON dans le projet."""
        self.project_name = project_name
        self.project_folder = os.path.join(*self.PROJECT_FOLDER, project_name)
        self.init_project_variables()
        file_path = os.path.join(self.project_folder, self.project_status_file_name)
        self.init_log_file()
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        
        self.status = data.get("status", "")
        self.relationship_manager_filename = data.get("relationship_manager_filename", "")
        # self.group_remationships = data.get("group_remationships", "")
        self.owner_id = data.get("owner_id", "")
        #self.person_life_list = data.get("person_life_list")
        self._project_vars = data.get("project_vars", {})
        self.group_relationships = None
        if (self.relationship_manager_filename != None):
            if(self.relationship_manager_filename != ""):
                self.relationship_manager = RelationshipManager(self, self.relations)
                file_to_load = os.path.join(self.project_folder, self.STORY_FOLDER, self.relationship_manager_filename)
                self.relationship_manager.load_file(file_to_load)
        if(self.load_person_base_data() == False):
            return False
        return True
    
    def load_ia_config(self):
        self.config = Config(self.CONFIG_FILE)
        self.ia_gest = IaGest(self)   

    def load_relations(self) -> bool:
        filename = os.path.join(self.APP_DATA_FOLDER, self.RELATION_FILE)
        try:
            with open(filename, "r", encoding="utf-8") as file:
                self.relations = json.load(file)
        except Exception as e:
            print(str(e))
            exit()
        return True

    def create_project(self, project_name) -> bool:
        self.project_name = project_name
        if(self.project_exist(project_name)):
            return False
        self.project_folder = os.path.join(*self.PROJECT_FOLDER, project_name)
        self.createFolder(os.path.join(self.project_folder, self.LOG_FOLDER))
        self.createFolder(os.path.join(self.project_folder, self.STORY_FOLDER))
        self.createFolder(os.path.join(self.project_folder, self.TARGET_FOLDER))
        Path(os.path.join(self.project_folder, self.PERSON_FILE)).touch()
        #Path(os.path.join(self.project_folder, self.PERSON_CONFIG_FILE)).touch()
        source_config_file = os.path.join(self.APP_DATA_FOLDER, self.PERSON_CONFIG_FILE)
        shutil.copy(source_config_file, os.path.join(self.project_folder, self.PERSON_CONFIG_FILE))
        self.init_project_variables()
        self.init_log_file()
        relationship_manager_filename_to_load = os.path.join(self.project_folder, self.STORY_FOLDER, self.RELATION_FILE)
        self.relationship_manager_filename = self.RELATION_FILE
        self.relationship_manager = RelationshipManager(self, self.relations)
        # self.relationship_manager.save_file(relationship_manager_filename_to_load)
        self.save_project()
        return True

    def init_project_variables(self):
        self.backup_folder = os.path.join(self.project_folder, self.BACKUP_FOLDER)
        self.project_status_file_name = self.project_name + ".json"

    def init_log_file(self):
        log_folder_name = os.path.join(self.project_folder, "log")
        Path(log_folder_name).mkdir(exist_ok=True)
        log_filename = os.path.join(log_folder_name, "{DateTime}")
        self.log_file.open_log_file(log_filename + ".log")

    def createFolder(self, folder_path : str):
        rep = Path(folder_path)
        rep.mkdir(parents=True, exist_ok=True)

    def project_exist(self, project_name : str) -> bool:
        project_path = os.path.join(*self.PROJECT_FOLDER)
        folder = os.path.join(project_path, project_name)
        if os.path.exists(folder) == False:
            return False
        return True

    def get_project_folder(self):
        project_path = os.path.join(*self.PROJECT_FOLDER)
        return os.path.join(project_path, self.project_name)

    def get_story_folder(self):
        story_path = os.path.join(self.get_project_folder(), self.STORY_FOLDER)
        return story_path

    def set_tmp_var(self, key : str, value):
        self._tmp_vars[key] = value

    def get_tmp_var(self, key : str):
        if (key in self._tmp_vars):
            return self._tmp_vars[key]
        return None
    
    def set_var(self, key : str, value : str):
        self._project_vars[key] = value 

    def get_var(self, key : str) -> str|None: 
        if(key in self._project_vars):
            return self._project_vars[key]
        return None

    def get_data_file(self, filename):
        result = None
        full_filename = os.path.join(self.APP_DATA_FOLDER, filename)
        with open(full_filename, "r", encoding="utf-8") as f:
            result = f.read()
        return result    

    def test_ia(self, request_type):    
        resultat = self.ia_gest.send_request(request_type, "presente-toi")
        print("resultat :" + str(resultat))

    def load_person_base_data(self) -> bool:
        person_filename = os.path.join(self.get_project_folder(), self.PERSON_FILE)
        person_config_filename = os.path.join(self.get_project_folder(), self.PERSON_CONFIG_FILE)
        try:
            with open(person_filename, "r", encoding="utf-8") as f:
                self.person_file = f.read()
           
                self.person_config_file = MachineConfig.load(person_config_filename)
                # self.person_config_file.load()
        except Exception as e:
            self.log_file.write(str(e))
            print(str(e))
            return False 

        #if(self.person_config_file == ""):
        #    self.log_file.write("project config file is empty")
        #    print("project config file is empty")
        #    return False    

        if(self.person_file == ""):
            self.log_file.write("project person file is empty")
            print("project person file is empty") 
            return False 
        return True    

    def get_strory_folder(self):
        return os.path.join(self.get_project_folder(), self.STORY_FOLDER)
    ######################################################################
    ## Getter/setter                                                    ##
    ######################################################################

    @property
    def project_name(self) -> str | None:
        return self._project_name

    @project_name.setter
    def project_name(self, value: str | None):
        self._project_name = value

    @property
    def project_folder(self) -> str | None:
        return self._project_folder

    @project_folder.setter
    def project_folder(self, value: str | None):
        self._project_folder = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = value

    @property
    def relationship_manager_filename(self) -> str:
        return self._relationship_manager_filename

    @relationship_manager_filename.setter
    def relationship_manager_filename(self, value: str):
        self._relationship_manager_filename = value

    @property
    def owner_id(self) -> str:
        return self._owner_id

    @owner_id.setter
    def owner_id(self, value: str):
        self._owner_id = value

    @property
    def log_file(self) -> str:
        return self._log_file

    @log_file.setter
    def log_file(self, value: str):
        self._log_file = value

    @property
    def relationship_manager(self) -> RelationshipManager | None:
        """Getter du group_relationships."""
        return self._relationship_manager

    @relationship_manager.setter
    def relationship_manager(self, value: RelationshipManager | None) -> None:
        """Setter du relationship_manager."""
        self._relationship_manager = value

    @property
    def config(self) -> Config | None:
        return self._config

    @config.setter
    def config(self, value: Config | None) -> None:
        self._config = value

    # Getter / Setter IaGest
    @property
    def ia_gest(self) -> IaGest | None:
        return self._ia_gest

    @ia_gest.setter
    def ia_gest(self, value: IaGest | None) -> None:
        self._ia_gest = value

    @property
    def person_file(self) -> str:
        return self._person_file

    @person_file.setter
    def person_file(self, value: str) -> None:
        self._person_file = value

    @property
    def person_config_file(self) -> MachineConfig:
        return self._person_config_file

    @person_config_file.setter
    def person_config_file(self, value: MachineConfig) -> None:
        self._person_config_file = value

    @property
    def relations(self):
        """Getter de l'objet relations."""
        return self._relations

    @relations.setter
    def relations(self, value):
        """Setter de l'objet relations."""
        self._relations = value