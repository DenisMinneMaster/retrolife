from ia_bot import IaBot
# from google import genai
from time import sleep
# from google.genai.errors import APIError
import time
#from google.genai.errors import ClientError
import re
import requests

class IaOllama(IaBot):
    REQ_PATH = "/api/generate"

    def __init__(self, app_project, id, inisection):
        super().__init__(app_project, id, inisection, "ollama")
        #super().setIaType("gemini")
        self.model = "default"
        self.wait_time=300
        self.small_wait_time = 30
        self.wait_time_multiply = 5
        self.timeout=600
        self.max_tries=5
        self.url = ""
        self.model = ""
        self.load_config()
        # self.set_client()

    def send_request(self, txt_request, txt_context = ""):
        success = False
        text_response = ""
        res = self.load_the_request(txt_request, txt_context)
        if(txt_context == ""):
            txt_full_request = txt_request
        else:
            txt_full_request = "contexte : " + txt_context + " - requete : " + txt_request 
        self._app_project.log_file.write(" request : " + txt_request)
        payload = {"model": self.model,"prompt": txt_full_request,"stream": False}

        if (res != None):
            return res
        delay = self.wait_time
        #print("pass 0" + str(self.maxTries))
        for x in range(self.max_tries):
            #print("test")
            try:
                addr = "http://" + self.url + self.REQ_PATH
                response = requests.post(addr,json=payload,timeout=self.timeout)# " http://192.168.129.106:11434/api/generate"
                response.raise_for_status()

                result = response.json()
                text_response =  result["response"]

                success = True
                break

            except requests.exceptions.ConnectionError:
                self._app_project.log_file.write(f"Erreur : impossible de joindre Ollama\n")

            except requests.exceptions.Timeout:
                self._app_project.log_file.write("Erreur : Délai d'attente dépassé.")
                print("Erreur : Délai d'attente dépassé.")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.max_tries}\n")
                print("Pas d'attente.  reprise directe")
                continue

            except requests.exceptions.RequestException as e:
                self._app_project.log_file.write(f"Erreur réseau : {e}\n")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.max_tries}\n")

                print(f"Erreur réseau, attente {delay} secondes")
                time.sleep(delay)
                delay *= self.wait_time_multiply
                continue
        
        #self.save_the_request(txt_request, txt_context, response.text)
        return text_response

    #def saveTheRequest(self, request):
    #    print("saving")

    def load_config(self):
        super().load_config()
        self.model = self.config.get_config_variable(self._ini_section, "model_" + str(self.id), "default")
        self.wait_time = int(self.config.get_config_variable(self._ini_section, "wait_time", "0"))
        self.small_wait_time = int(self.config.get_config_variable(self._ini_section, "small_wait_time", "0"))
        self.max_tries = int(self.config.get_config_variable(self._ini_section, "maxtries", "0"))
        self.wait_time_multiply =  int(self.config.get_config_variable(self._ini_section, "wait_time_multiply", "5"))
        self.url = self.config.get_config_variable(self._ini_section, "url", "0")
        self.model = self.config.get_config_variable(self._ini_section, "model", "0")

    def __str__(self):
        result = str(super());
        result += "model : " + self.model + "\r\n"
        return result

    def set_history_file(self, history_file):
        self.history_file = history_file

    def retry_delay_to_seconds(delay):
        if not delay:
            return 0
        unit = delay[-1].lower()
        value = float(delay[:-1])
        factors = {
            "s": 1,
            "m": 60,
            "h": 3600,
            "d": 86400,
        }
        if unit not in factors:
            self._project.log_file.write(f"Unité inconnue : {unit}")
        return value * factors[unit]

#response = client.models.generate_content(
#    model="gemini-2.5-flash",
#    contents="Explique-moi ce qu'est l'intelligence artificielle en 3 phrases."
#)

#print(response.text)
