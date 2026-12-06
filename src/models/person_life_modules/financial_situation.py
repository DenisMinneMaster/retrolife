
from .base_module import BaseModule
from .description_helper import describe_module

class FinancialSituation(BaseModule):

    DEFAULTS = {
        "economic_level": "",
        "income_sources": [],
        "bank_accounts": [],
        "loans": [],
        "mortgage": None,
        "savings": None,
        "monthly_expenses": [],
        "financial_habits": ""
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "SITUATION FINANCIÈRE",
            self.to_dict(),
            include_empty
        )

