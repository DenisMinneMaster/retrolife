
class IaBot:

    def __init__(self, app_project, id, ini_section, ia_type):
        self._app_project = app_project
        self.api_key = ""
        self.ia_type = ia_type
        self._ini_section = ini_section
        self.wait_time = 0
        self.timeout : int = 500
        self.phase : int = -1
        self._request_history = app_project.get_tmp_var("request_history")
        self.config = app_project.config# app_project.get_tmp_var("config_file")
        self.id = id
        # self._log_file = project.log_file
        self.load_config()


#    def __init__(self, api_Key):
#        self.api_Key = api_Key

    def send_request(self, txtRequest, txtContext = ""):
        pass

    def load_config(self):
        #print("self.ia_type :" + self.ia_type)
        #print("api_key :" + str(self.id))
        self.api_key = self.config.get_config_variable(self._ini_section, "api_key_" + str(self.id), "")
        self.wait_time = int(self.config.get_config_variable(self._ini_section, "wait_time", "0"))
        self.timeout = int(self.config.get_config_variable(self._ini_section, "timeout", "0"))
        
    def __str__(self):
        result = ""
        result += "api_Key : " + self.api_Key + "\r\n"
        result += "ia_type : " + self.ia_type + "\r\n"
        result += "wait_time : " + str(self.wait_time) + "\r\n"
        result += "id : " + str(self.id) + "\r\n"
        return result

    def load_the_request(self, request, context):
        if (self._request_history == None):
            return None
        response = self._request_history.get_response(self.ia_type, self.phase, request, context)
        if(response == None):
            return None
        
        return response
        

    def save_the_request(self, request, context, response):
        if (self._request_history != None):
            self.project.log_file.write("ia_type : " + str(self.ia_type))
            self.project.log_file.write("phase : " + str(self.phase))
            self.project.log_file.write("request : " + str(request))
            self.project.log_file.write("response : " + str(response))
            self._request_history.add(str(request), context, str(response), str(self.ia_type), str(self.phase))

    def clear_the_request(self, request, context ):
        if (self._request_history != None):
            self._request_history.delete(self.ia_type, self.phase, request, context)
        
    def get_ia_sleep_time(num_tries):
        pass

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        self._id = value

    # Property ia_type
    @property
    def ia_type(self):
        return self._ia_type

    @ia_type.setter
    def ia_type(self, value):
        self._ia_type = value

    # Property api_key
    @property
    def api_key(self):
        return self._api_key

    @api_key.setter
    def api_key(self, value):
        self._api_key = value

    # Property phase
    @property
    def phase(self):
        return self._phase

    @phase.setter
    def phase(self, value):
        self._phase = value

    # Property timeout
    @property
    def timeout(self) -> int:
        return self._timeout

    @timeout.setter
    def timeout(self, value):
        try:
            self._timeout = int(value)
        except (ValueError, TypeError):
            raise ValueError("Le timeout doit etre un nombre entier valide.")
