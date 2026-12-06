from ia_bot import IaBot
# from google import genai
from time import sleep
from openai import OpenAI, APIError, APIConnectionError, RateLimitError

#from google.genai.errors import APIError
import time
#from google.genai.errors import ClientError
import openai
#from openai import OpenAI

import re
import requests

class IaOpenRouter(IaBot):
    def __init__(self, app_project, id, ini_section, iaType):
        super().__init__(app_project, id,  ini_section, iaType)
        self.model = "default"
        self._app_project = app_project
        #self.id = id
        self.wait_time=300
        self.small_wait_time = 30
        self.wait_time_multiply = 5
        self.max_tries=5
        self.load_config()
        self.set_client()
        self.model=""

    def set_model(self, value):
        self.model = value         

    def send_request(self, txt_request, txt_context = ""):
        success = False
        res = self.load_the_request(txt_request, txt_context)
        if (res != None):
            return res
        if(txt_context == ""):
            txt_full_request = txt_request
        else:
            txt_full_request = "contexte : " + txt_context + " - requete : " + txt_request
        self._app_project.log_file.write(" request : " + txt_request)
        delay = self.wait_time
        texte = ""
        if(self.max_tries == 0):
            print("maxtires is set to 0")
            self._app_project.log_file.write("maxtires is set to 0")
        for x in range(self.max_tries):
            #print("try : "+ str(x))
            try:
                client = OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=self.api_key
                )
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "user", "content": txt_full_request}
                    ]
                )

                texte = response.choices[0].message.content
                #self.logFile.write("success result is :" + str(texte))
                if(texte == None):
                    continue
                success = True
                break

            except openai.APIError as e:
                print(f"API error: {e}")
                self._app_project.log_file.write(f"Erreur réseau : {e}\n")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.maxTries}\n")
                self._app_project.log_file.write(f"Erreur réseau, attente {delay} secondes")

                print(f"Erreur réseau, attente {delay} secondes")
                time.sleep(delay)
                delay *= self.wait_time_multiply
                continue

            except APIConnectionError as e:
                self._app_project.log_file.write(f"Erreur de connexion : {e}\n")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.maxTries}\n")
                self._app_project.log_file.write(f"Erreur de connexion, attente {delay} secondes")

                print(f"Erreur réseau, attente {delay} secondes")
                time.sleep(delay)
                delay *= self.wait_time_multiply
                continue

            except RateLimitError as e:
                print(f"Erreur réseau, attente {delay} secondes")
                self._app_project.log_file.write(f"Erreur de connexion : {e}\n")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.maxTries}\n")
                self._app_project.log_file.write(f"RateLimitError, attente {delay} secondes")

                time.sleep(delay)
                delay *= self.wait_time_multiply
                continue

            except APIError as e:
                print("Erreur API :", e)

            except requests.exceptions.RequestException as e:
                self._app_project.log_file.write(f"Erreur réseau : {e}\n")
                self._app_project.log_file.write(f"Tentative {x + 1}/{self.maxTries}\n")

                print(f"Erreur réseau, attente {delay} secondes")
                time.sleep(delay)
                delay *= self.wait_time_multiply
                continue

            except Exception as e:
                print(f"Unexpected error: {e}")
                self._app_project.log_file.write(f"Unexpected error: {e}")
                continue


            except requests.exceptions.RequestException as e:
                self._app_project.log_file.write(f"Erreur API : {e}")
                self._app_project.log_file.write("try error : " + str(x + 1) + "/" + str(self.maxTries))
        
        if(not success):
            return None
    
        self.save_the_request(txt_request, txt_context, texte)
        return texte

    #def saveTheRequest(self, request):
    #    print("saving")

    def set_client(self):
        #print("api key is " + self.apiKey)
        #self.client = genai.Client(api_key=self.apiKey)
        #self.client=client = OpenAI(api_key=self.apiKey, base_url="https://openrouter.ai/api/v1",)
        pass

    def load_config(self):
        #print("test :" + self.iaType)
        super().load_config()
        self.model = self.config.get_config_variable(self._ini_section, "model_" + str(self.id), "default")
        self.wait_time = int(self.config.get_config_variable(self._ini_section, "waittime", "0"))
        self.small_wait_time = int(self.config.get_config_variable(self._ini_section, "smallwaittime", "0"))
        self.max_tries = int(self.config.get_config_variable(self._ini_section, "maxTries", "0"))
        self.wait_time_multiply =  int(self.config.get_config_variable(self._ini_section, "wait_time_multiply", "5"))

    def __str__(self):
        result = str(super());
        result += "model : " + self.model + "\r\n"
        return result

    def setHistoryFile(self, historyFile):
        self.history_file = historyFile

    def retry_delay_to_seconds(self, delay):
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
            self._app_project.log_file.write(f"Unité inconnue : {unit}")
        return value * factors[unit]

    def getIasleepTime(self, numTries):
        return self.wait_time * numTries * self.wait_time_multiply 
#response = client.models.generate_content(
#    model="gemini-2.5-flash",
#    contents="Explique-moi ce qu'est l'intelligence artificielle en 3 phrases."
#)

#print(response.text)
