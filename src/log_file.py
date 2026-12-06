from datetime import datetime
import os
 

class LogFile():
    def __init__(self):
        self.log_filename = ""
        self.opened = False
        self.tmp_log = ""
        
    def open_log_file(self, log_filename = "log.txt"):
        if (self.opened):
            return False
        else:    
            self.log_filename = log_filename
            self.log_filename = self.log_filename.replace("{Date}", datetime.now().strftime("%Y%m%d"))
            self.log_filename = self.log_filename.replace("{DateTime}", datetime.now().strftime("%Y%m%d-%H%M%S"))
            try: 
                self.log_file = open(self.log_filename, 'a')
                self.opened = True
                self.log_file.write(self.tmp_log) 
                return True
            except:
                print("cannot open log file " + self.log_filename)  
                return False
  
    def close_log_file(self):
        if (self.opened):
            return
        self.log_file.close()    
                                
    def write_no_time(self, text):
        if(self.opened):
            self.log_file.write(text + "\n") 
        else:
            self.tmp_log = self.tmp_log + text + "\n"   
                    
    def write(self, text):
        self.write_no_time(datetime.now().strftime("%Y%m%d-%H:%M:%S : ") + text)
        
    def clear_tmp_log(self):
        self.tmp_log = ""    
        
if (__name__ == "__main__"): 
    test = LogFile()
    test.open_log_file("test{DateTime}.log")
        
                 
