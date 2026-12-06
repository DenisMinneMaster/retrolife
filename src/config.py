import configparser
import log_file

class Config():

    def __init__(self, config_filename = "config.ini"):
        self.config_filename = config_filename
        self.config = configparser.ConfigParser()   
        self.load_config()     

    def load_config(self):
        try:
            self.config.read(self.config_filename)
            return True
        except:
            return False #File not found.  creating a neuw file
        
    def save_config(self, new_config_filename = ""):
        if(new_config_filename != ""):
            self.config_filename = new_config_filename 
        with open(self.config_filename, 'w') as conf:
            self.config.write(conf)
                
    def get_config_variable(self, section, key, defaultvalue):
        try:
            return self.config.get(section, key)
        except:
            return defaultvalue

    def get_config_section_list(self):
        try:
            return self.config.sections()
        except:
            return ""

    def get_config_key_list(self, section):
        if(section in self.get_config_section_list()):
            return dict(self.config.items(section))
        return {}

    def is_set_config_variable(self, section, key):
        try:
            self.config.get(section, key)
            return True
        except:
            return False
        
    def set_config_variable(self, section, key, value):    
        if(not (section in self.config.sections())):
            self.config[section] = {}
        self.config[section][key] = value

    def write_config(self, logfile):
        for each_section in self.config.sections():
            for (each_key, each_val) in self.config.items(each_section):
                logfile.write("[" + each_section + "]" + each_key + "=" + each_val)

if (__name__ == "__main__"):    
    config = Config()
    config.save_config()
    config.set_variable("Main", "targetFolder", "../output/")
    config.save_config()
    config.write_config()
    
