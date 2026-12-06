
from .base_module import BaseModule
from .description_helper import describe_module

class ProfessionalLife(BaseModule):

    DEFAULTS = {
        "employment_status": "",
        "current_employer": {
            "name": "",
            "industry": "",
            "location": ""
        },
        "job_title": "",
        "job_description": "",
        "start_date": None,
        "work_schedule": "",
        "salary": {
            "amount": None,
            "currency": "",
            "period": ""
        },
        "colleagues": [],
        "career_history": [],
        "professional_habits": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "VIE PROFESSIONNELLE ET CARRIÈRE",
            self.to_dict(),
            include_empty
        )

