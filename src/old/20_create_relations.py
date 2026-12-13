import os
from app_base_module import AppBaseModule
from app_project import AppProject
from person_tools import *
from p_inv_search import *
from person_life import *
import re
from relation_spec import *
#( LINK_REGISTRY, DOCUMENT_CATEGORIES, TOPIC_CATEGORIES, MACHINE_ROLES,)

class CreateRelations(AppBaseModule):
    DEFAULT_DESCRIPTION = "Creating main computer owner"
    MODULE_ORDER = 20
    MODULE_ENABLED = True
    REQUEST_FILE = "relation_request.txt"
    EMPTY_TEMPLATE = "relation_empty.txt"
    REQUEST_TYPE = "codegenerator"
    BATCH_SIZE = 10

    def execute_treatment(self) -> bool:
        ia_gest = self._app_project.ia_gest # self.ia_gest.send_request(request_type, "presente-toi")
        period_start = str(self._app_project.person_config_file.period_start)
        period_end = str(self._app_project.person_config_file.period_end)
        period = str(period_start) + " - " + str(period_end)
        used_computer = self._app_project.person_config_file.machine_summary()
        # output_format_text = self._app_project.get_data_file(self.EMPTY_TEMPLATE) 
        main_person_id = self._app_project.relationship_manager.main_person_id   
        main_person = self._app_project.relationship_manager.get_person(main_person_id)
        main_person_dict = main_person.to_dict()
        # owner_description = main_person.get_description()
        owner_birth_year = str(main_person.identity.birth.date)
        machine_constraints = self._app_project.person_config_file.machine_summary()
        owner_description = main_person.get_description(level = DescriptionLevel.STANDARD)
        request_text = self._app_project.get_data_file(self.REQUEST_FILE)
        if ( request_text == None ):
            self.module_write("request file not found")
            return False
        output_format_text = self._app_project.get_data_file(self.EMPTY_TEMPLATE)
        if ( output_format_text == None ):
            self.module_write("empty template file not found")
            return False

        already_created = []

        ##############################################
        slots = get_slots(main_person_dict)
        batches = group_slots(slots, max_batch=8)

        for batch in batches:
            label = batch["link_type"]
            if label not in LINK_CODE:
                print(f"Lot ignoré (type non géré : {label!r}) : "
                    f"{[s['slot_id'] for s in batch['slots']]}")
                continue

            link_type = LINK_CODE[label]      # "FRIEND"
            link_desc = batch["link_desc"]    # "ami proche ou de longue date de la personne principale"

            prompt = self.build_contacts_request(
                request_text,
                output_format=output_format_text,
                link_type=link_type,
                link_desc=link_desc,
                batch_size=batch["batch_size"],
                batch_number=batch["batch_number"],
                batch_total=batch["batch_total"],
                slots_text=self.format_slots_section(batch),
                period=period,
                owner_description=owner_description,
                owner_birth_year=owner_birth_year,
                machine_constraints=machine_constraints,
                already_created=already_created,
            )
            ##############################################
        return True
        print(batches)
        for batch in batches:
            print(batch)
            for slot in batch["slots"]:
                print(slot)




        #self.build_contacts_request( request_text, empty_template_txt, link_type: str, batch_size: int, batch_number: int, batch_total: int, period: str, owner_description: str, owner_birth_year: int,machine_constraints: str,slots: list[dict],already_created: list | None = None) -> str:
        


        request_text = request_text.replace("{{PERIOD}}", period)
        request_text = request_text.replace("{{OWNER_DESCRIPTION}}", main_person_description)
        request_text = request_text.replace("{{MACHINE_CONSTRAINTS}}", used_computer)
        request_text = request_text.replace("{{BATCH_SIZE}}", self.BATCH_SIZE)
    


        
        request_text = request_text.replace("{{PERSONLIFE_JSON_SCHEMA}}", empty_template_txt)
        request_text = request_text.replace("{{PERSON_INFORMATION}}", self._app_project.person_file)
        request_text = request_text.replace("{{PROJECT_CONTEXT}}", "")
        request_text = request_text.replace("{{PERIOD_START}}", period_start)
        request_text = request_text.replace("{{PERIOD_END}}", period_end)
        request_text = request_text.replace("{{ADDITIONAL_INSTRUCTIONS}}", additional_instructions)
        request_text = request_text.replace("{{USED_COMPUTER}}", used_computer)
        result = ia_gest.send_request(self.REQUEST_TYPE, request_text)
        #with open("persontest.txt", "a", encoding="utf-8") as f:
        #    f.write(result)
        #with open("fathertest1.json", "r", encoding="utf-8") as f:
        #    result = f.read()
        person = parse_person(result)
        if(person == None):
            print("parsinf failed")
        full_filename_path = os.path.join(self._app_project.get_strory_folder(), "PERSON_001.json")     
        print("save as " + str(full_filename_path))
        person.savefile(full_filename_path)
        person.person_id = "PERSON_001"
        self._app_project.relationship_manager.add_person(person)
        self._app_project.relationship_manager.main_person_id = person.person_id
        exit()
        # Utilisation
        prompt = build_contacts_request(
            request_text,                       # le prompt "Tu es un générateur de personnages..."
            output_format=output_format_text,   # la structure {"contacts": [...]}
            link_type="FRIEND",
            batch_size=3,
            batch_number=1,
            batch_total=2,
            period="1996-2001",
            owner_description=person.get_description("standard"),
            owner_birth_year=1958,
            machine_constraints="Packard Bell Pentium 133, Windows 95, modem 33,6 k, imprimante jet d'encre",
            slots=[
                {"slot_id": "P_INV_003"},
                {"slot_id": "P_INV_004", "first_name": "Marie", "last_name": "Dupont"},
                {"slot_id": "P_INV_005", "constraints": "né après 1960"},
            ],
            already_created=["Jean Lambert", "Odette Vanhove"],
        )
        return True
        
    def to_do(self, app_project : AppProject) -> int:
        return 0




    def format_slots(slots: list[dict]) -> str:
        """
        slots : [{"slot_id": "P_INV_003",
                "first_name": "Marie", "last_name": "Dupont",   # optionnels (nom imposé)
                "constraints": "née entre 1940 et 1950"}, ...]
        """
        lines = []
        for s in slots:
            parts = [f"- slot_id : {s['slot_id']}"]
            if s.get("first_name") or s.get("last_name"):
                name = f"{s.get('first_name', '')} {s.get('last_name', '')}".strip()
                parts.append(f"nom imposé : {name}")
            if s.get("constraints"):
                parts.append(s["constraints"])
            lines.append(" | ".join(parts))
        return "\n".join(lines)


    def format_already_created(people: list) -> str:
        """people : liste de "Prénom Nom" ou de dicts avec first_name / last_name."""
        if not people:
            return "(aucune)"
        names = []
        for p in people:
            if isinstance(p, dict):
                p = f"{p.get('first_name', '')} {p.get('last_name', '')}".strip()
            names.append(f"- {p}")
        return "\n".join(names)


    def build_contacts_request( request_text: str, output_format: str, link_type: str, batch_size: int, batch_number: int, batch_total: int, period: str, owner_description: str, owner_birth_year: int,machine_constraints: str,slots: list[dict],already_created: list | None = None) -> str:
        if link_type not in LINK_REGISTRY:
            raise ValueError(f"Type de lien inconnu : {link_type}")
        if len(slots) != batch_size:
            raise ValueError(f"{len(slots)} emplacements pour un lot de {batch_size}")

        spec = LINK_REGISTRY[link_type]

        # --- Valeurs dérivées du type de lien ---
        age_min, age_max = spec["age"]
        link_desc = (
            f"{spec['desc']} ; année de naissance plausible entre "
            f"{owner_birth_year + age_min} et {owner_birth_year + age_max}"
            + ("; même nom de famille que la personne principale" if spec["surname"] else "")
        )
        qualifiers = " | ".join(spec["qualifiers"])
        topics = " | ".join(sorted(set().union(*TOPIC_CATEGORIES.values())))
        doc_types = " | ".join(sorted(
            set().union(*(DOCUMENT_CATEGORIES[c] for c in spec["categories"]))
        ))
        machine_roles = "\n".join(f"  - {k} : {v}" for k, v in MACHINE_ROLES.items())

        # --- Étape 1 : injecter le format de sortie dans la requête ---
        text = request_text.replace("{{OUTPUT_FORMAT}}", output_format.strip())

        # --- Étape 2 : remplacer tout le reste (y compris dans le format) ---
        replacements = {
            "{{PERIOD}}": period,
            "{{OWNER_DESCRIPTION}}": owner_description.strip(),
            "{{OWNER_BIRTH_YEAR}}": str(owner_birth_year),
            "{{MACHINE_CONSTRAINTS}}": machine_constraints.strip(),
            "{{BATCH_SIZE}}": str(batch_size),
            "{{BATCH_SIZE}}": str(batch_size),          # version à une accolade du format added {}
            "{{BATCH_NUMBER}}": str(batch_number),
            "{{BATCH_TOTAL}}": str(batch_total),
            "{{LINK_TYPE}}": link_type,
            "{{LINK_TYPE_DESCRIPTION}}": link_desc,
            "{{SLOTS}}": self.format_slots(slots),
            "{{ALREADY_CREATED}}": self.format_already_created(already_created or []),
            "{{QUALIFIERS}}": qualifiers,
            "{{TOPICS}}": topics,
            "{{DOCUMENT_TYPES}}": doc_types,
            "{{MACHINE_ROLES}}": machine_roles,
        }
        for placeholder, value in replacements.items():
            text = text.replace(placeholder, value)

        leftovers = re.findall(r"\{\{[A-Z_]+\}\}|\{[A-Z_]+\}", text)
        if leftovers:
            raise ValueError(f"Placeholders non remplacés : {sorted(set(leftovers))}")

        return text



