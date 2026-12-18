import os
import json
from app_base_module import AppBaseModule
from app_project import AppProject
from person_tools import *
#from p_inv_search import *
from person_life import *
from typing import Optional
from relation_spec_data import *
from relationship import *
import re
#from relation_spec import *
#( LINK_REGISTRY, DOCUMENT_CATEGORIES, TOPIC_CATEGORIES, MACHINE_ROLES,)

class CreateRelations(AppBaseModule):
    DEFAULT_DESCRIPTION = "Creating main computer owner"
    MODULE_ORDER = 20
    MODULE_ENABLED = True
    REQUEST_FILE = "relation_request.txt"
    EMPTY_TEMPLATE = "relation_empty.txt"
    REQUEST_TYPE = "codegenerator"
    BATCH_SIZE = 10
    BATCH_NUMBER_KEY = "batch_number"
    MAX_PASS_COUNT = 10

    #def __init__(self):
    #    super.__init__()
        

    def execute_treatment(self) -> bool:
        ia_gest = self._app_project.ia_gest # self.ia_gest.send_request(request_type, "presente-toi")
        period_start = str(self._app_project.person_config_file.period_start)
        period_end = str(self._app_project.person_config_file.period_end)
        period = str(period_start) + " - " + str(period_end)
        used_computer = self._app_project.person_config_file.machine_summary()
        # output_format_text = self._app_project.get_data_file(self.EMPTY_TEMPLATE) 
        main_person_id = self._app_project.relationship_manager.main_person_id   
        main_person = self._app_project.relationship_manager.get_person(main_person_id)
        qualifier_list_txt = self.get_qualifier_list_txt()
        topics_list_txt = self.get_topics_list_txt()
        machine_role_list_txt = self.get_machine_role_list_txt()
        document_types_list_txt = self.get_document_types_list_txt()
        main_person_dict = main_person.to_dict()
        batch_num_key = self.get_batch_number_key_name()

        dict_data_relations_txt_filename = os.path.join(self._app_project.get_strory_folder(), "relation_source.json")
        try:
            with open(dict_data_relations_txt_filename, "r", encoding="utf-8") as f:
                relation_list_txt = f.read()
        except Exception as e:
            self.module_write(str(e))        
        relation_list = json.loads(relation_list_txt)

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

        output_format_text = output_format_text.replace("{{QUALIFIERS}}", qualifier_list_txt)
        output_format_text = output_format_text.replace("{{TOPICS}}", topics_list_txt)
        output_format_text = output_format_text.replace("{{MACHINE_ROLES}}", machine_role_list_txt)
        output_format_text = output_format_text.replace("{{DOCUMENT_TYPES}}", document_types_list_txt)

        if(self._app_project.get_var(batch_num_key) == None):
            self._app_project.set_var(batch_num_key, 1)

        while(self.batch_work_to_do_count(relation_list) != 0):
            item_count, person_list_txt = self.get_batch_person_list(relation_list)
            if(item_count == 0 ):
                break
            batch_num = self._app_project.get_var(batch_num_key)
            total_item_to_do = self.batch_work_to_do_count(relation_list)
            batch_total = batch_num
            if (total_item_to_do > item_count):
                batch_total += 1

            request_text = request_text.replace("{{PERIOD}}", period)
            request_text = request_text.replace("{{OWNER_DESCRIPTION}}", owner_description)
            request_text = request_text.replace("{{MACHINE_CONSTRAINTS}}", machine_constraints)
            request_text = request_text.replace("{{OWNER_BIRTH_YEAR}}", owner_birth_year) 

            request_text = request_text.replace("{{BATCH_SIZE}}", str(item_count))
            request_text = request_text.replace("{{BATCH_NUMBER}}", str(batch_num))
            request_text = request_text.replace("{{BATCH_TOTAL}}", str(batch_total))

            request_text = request_text.replace("{{PERSONS}}", person_list_txt)

            request_text = request_text.replace("{{OUTPUT_FORMAT}}", output_format_text)

            pass_count = 0  #MAX_PASS_COUNT
            no_error = False
            while (not no_error):
                self.module_write("pass : " + str(pass_count))
                no_error = True
                debug_filename = "debug/relation_batch_" + str(batch_num) + ".txt"
                self.module_write("debug_mode : " + str(self._app_project.get_tmp_var("app_debug_mode")))
                if(self._app_project.get_tmp_var("app_debug_mode") == False):
                    result = ia_gest.send_request(self.REQUEST_TYPE, request_text)
                else:
                    with open(debug_filename, "r", encoding="utf-8") as f:
                        result = f.read()
                if(self._app_project.get_tmp_var("app_debug_mode_set_files")):        
                    with open(debug_filename, "w", encoding="utf-8") as f:
                        f.write(result)
                errors = self.validate_relation_list(result)
                pass_count += 1
                if(errors):
                    no_error = False
                    if(pass_count >= self.MAX_PASS_COUNT):
                        self.module_write("too many tries -> aborting !")
                        return False
                    
            #label = self.get_user_relation_status_label(relation_list_item["person_id"])
            #status = self._app_project.get_var(label)
            data = json.loads(result)
            relations = self._app_project.relations
            for contac_item in data["contacts"]:
                relation = Relationship.from_slot(contac_item, main_person_id, relations)# from_slot
                label = self.get_user_relation_status_label(contac_item["person_id"])
                self._app_project.set_var(label, "DONE")
            batch_num += 1
            self._app_project.set_var(batch_num_key, batch_num)
        exit()    
        return True
        
    def to_do(self, app_project : AppProject) -> int:
        return 0

    def get_batch_person_list(self, relation_list : list) -> tuple[int, str]:
        result : str = ""
        item_count = 0
        for relation_list_item in relation_list:
            #label = self.get_module_name() + "_" + relation_list_item["person_id"]
            label = self.get_user_relation_status_label(relation_list_item["person_id"])
            status = self._app_project.get_var(label)
            if(not status):
                rel_person_txt = ""
                for key, value in relation_list_item.items():
                    if (rel_person_txt != ""):
                        rel_person_txt += " - "
                    rel_person_txt += str(key) + " : " + str(value)   
                result += rel_person_txt + "\n"
                item_count += 1
                # self._app_project.set_var(label, "DONE") # if it crash, it will think that is done
                if(item_count >= self.BATCH_SIZE):
                    return item_count, result
        return item_count, result       

    def get_user_relation_status_label(self, person_id):
        label = self.get_module_name() + "_" + person_id
        status = self._app_project.get_var(label)

    def batch_work_to_do_count(self, relation_list) -> int:
        result = 0
        for relation_list_item in relation_list:
            label = self.get_module_name() + "_" + relation_list_item["person_id"]
            status = self._app_project.get_var(label)
            if(not status):
                result += 1
        return result   

    def get_batch_number_key_name(self) -> str:
        return self.get_module_name() + "_" + self.BATCH_NUMBER_KEY    

    def validate_relation_list(self, result):
        pass

    def get_qualifier_list_txt(self) -> str:
        link_registry = LINK_REGISTRY
        result = ""
        for key, value in link_registry.items():
            result_item = ""
            qualifier_list = value["qualifiers"]
            for data_item in qualifier_list:
                if (result_item != ""):
                    result_item += " | "
                result_item += data_item
            result_item = key + " ( " + result_item + " ) "
            if (result != ""):
                result += ", "
            result += result_item
        return result    

    def get_topics_list_txt(self) -> str:
        topics = TOPICS
        result = ""
        for topic_item in topics:
            if (result != ""):
                result += " | "
            result += topic_item
        return result        

    def get_machine_role_list_txt(self) -> str:
        machine_roles = MACHINE_ROLES
        result = ""
        for machine_role_item in machine_roles:
            if(result != ""):
                result += " | "
            result += machine_role_item 
        return result    
    
    def get_document_types_list_txt(self) -> str:
        document_types = DOCUMENT_TYPES
        result = ""
        for document_type_item in document_types:
            if(result != ""):
                result += " | "
            result += document_type_item
        return result        

############################################################
## VALIDATOR
############################################################

    SEXES = {"M", "F"}
    STATUSES = {"ACTIVE", "DISTANT", "ESTRANGED", "BROKEN", "DECEASED"}
    TONES = {"WARM", "AFFECTIONATE", "FORMAL", "RESPECTFUL", "COLD",
             "TENSE", "CONFLICTUAL", "DEPENDENT"}
    PRONOUNS = {"TU", "VOUS"}
    FREQUENCIES = {"DAILY", "WEEKLY", "MONTHLY", "QUARTERLY", "YEARLY", "RARE", "NEVER"}
    CHANNELS = {"VISIT", "LETTER", "GREETING_CARD", "PHONE", "EMAIL",
                "INSTANT_MESSAGING", "FORUM", "NONE"}
    CONTACT_DETAILS = {"POSTAL_ADDRESS", "EMAIL", "PHONE"}
    IMPORTANCES = {"NONE", "RARE", "REGULAR", "MAJOR"}
    DOC_COUNT = {"NONE": (0, 0), "RARE": (0, 1), "REGULAR": (1, 2), "MAJOR": (2, 3)}
    CHANNEL_NEEDS = {"LETTER": "POSTAL_ADDRESS", "GREETING_CARD": "POSTAL_ADDRESS",
                     "PHONE": "PHONE", "EMAIL": "EMAIL"}
    START_RE = re.compile(r"^(\d{4})(?:-(0[1-9]|1[0-2]))?$")

    def validate_contacts(self, result, batch, *,
                          qualifiers, topics, document_types, machine_roles,
                          period_end_year: int,
                          owner_birth_year: Optional[int] = None,
                          allowed_channels: Optional[set] = None,
                          already_created_names: Optional[set] = None,
                          id_key: str = "slot_id"):
        """
        result  : dict décodé de la réponse IA ({"contacts": [...]})
        batch   : personnes attendues, liste de dicts avec au minimum
                  person_id, relation_code ; optionnels : first_name, last_name,
                  gender, birth_date, relation_start_date, relation_end_date
        qualifiers, topics, document_types, machine_roles : ensembles de valeurs autorisées
        period_end_year   : année de fin de période
        owner_birth_year  : année de naissance du personnage principal
        allowed_channels  : canaux plausibles pour l'époque (ex. sans EMAIL avant 1995) ;
                            None = pas de contrôle
        already_created_names : {"prénom nom", ...} en minuscules, pour éviter les doublons
        Renvoie (errors, warnings).
        """
        errors, warnings = [], []
        qualifiers, topics = set(qualifiers), set(topics)
        document_types, machine_roles = set(document_types), set(machine_roles)
        already = {n.lower() for n in (already_created_names or set())}

        # ---------- enveloppe ----------
        if not isinstance(result, dict) or not isinstance(result.get("contacts"), list):
            return ['la réponse doit être un objet {"contacts": [...]}'], []
        contacts = result["contacts"]
        expected = {p["person_id"]: p for p in batch}

        if len(contacts) != len(batch):
            errors.append(f"{len(contacts)} contacts reçus, {len(batch)} attendus")

        ids = [c.get(id_key) if isinstance(c, dict) else None for c in contacts]
        if len(ids) != len(set(ids)):
            errors.append(f"{id_key} en doublon")
        if set(ids) - set(expected):
            errors.append(f"{id_key} inconnus : {sorted(map(str, set(ids) - set(expected)))}")
        if set(expected) - set(ids):
            errors.append(f"{id_key} manquants : {sorted(set(expected) - set(ids))}")

        seen_names = set()

        for i, c in enumerate(contacts):
            if not isinstance(c, dict):
                errors.append(f"contacts[{i}] n'est pas un objet")
                continue
            cid = c.get(id_key) or f"contacts[{i}]"
            exp = expected.get(cid, {})

            def err(msg): errors.append(f"{cid}: {msg}")
            def warn(msg): warnings.append(f"{cid}: {msg}")
            def need(obj, key, where):
                if not isinstance(obj, dict) or key not in obj:
                    err(f"{where}.{key} manquant")
                    return None
                return obj[key]
            def enum(value, allowed, where):
                if value not in allowed:
                    err(f"{where} invalide : {value!r}")

            person = need(c, "person", "")
            link = need(c, "link", "")
            if person is None or link is None:
                continue

            # ---------- person ----------
            name = need(person, "name_hint", "person")
            sex = need(person, "sex", "person")
            by = need(person, "birth_year", "person")
            for k in ("residence_hint", "description"):
                v = need(person, k, "person")
                if v is not None and not (isinstance(v, str) and v.strip()):
                    err(f"person.{k} vide")

            if isinstance(name, str):
                key = name.strip().lower()
                if not key or len(key.split()) < 2:
                    err(f"person.name_hint doit être 'Prénom Nom' : {name!r}")
                if key in seen_names:
                    err(f"nom en doublon dans le lot : {name!r}")
                if key in already:
                    err(f"nom déjà créé : {name!r}")
                seen_names.add(key)
                if exp.get("first_name") and exp.get("last_name"):
                    want = f"{exp['first_name']} {exp['last_name']}".lower()
                    if key != want:
                        err(f"nom {name!r} différent de la valeur imposée {want!r}")
            if sex is not None:
                enum(sex, self.SEXES, "person.sex")
                g = exp.get("gender")
                if g in self.SEXES and sex != g:
                    err(f"sex {sex!r} différent du genre imposé {g!r}")
            if by is not None:
                if isinstance(by, bool) or not isinstance(by, int):
                    err(f"person.birth_year doit être un entier : {by!r}")
                else:
                    if by > period_end_year:
                        err(f"birth_year {by} postérieure à la période")
                    bd = str(exp.get("birth_date") or "")[:4]
                    if bd.isdigit() and int(bd) != by:
                        err(f"birth_year {by} différent de birth_date imposée {exp['birth_date']}")
                    code = exp.get("relation_code") or link.get("type")
                    if owner_birth_year:
                        gap = owner_birth_year - by
                        if code in ("FATHER", "MOTHER") and gap < 15:
                            warn(f"{code} né(e) {gap} ans avant le personnage")
                        if code == "GRANDPARENT" and gap < 30:
                            warn(f"GRANDPARENT né(e) {gap} ans avant le personnage")
                        if code == "CHILD" and gap > -15:
                            warn("CHILD né(e) moins de 15 ans après le personnage")
            desc = person.get("description")
            if isinstance(desc, str) and len(re.findall(r"[.!?](?:\s|$)", desc)) > 2:
                warn("description de plus de 2 phrases")

            # ---------- link ----------
            ltype = need(link, "type", "link")
            if exp.get("relation_code") and ltype != exp["relation_code"]:
                err(f"link.type {ltype!r} différent du relation_code imposé {exp['relation_code']!r}")

            quals = need(link, "qualifiers", "link")
            if isinstance(quals, list):
                if len(quals) > 2:
                    err("plus de 2 qualifiers")
                bad = [q for q in quals if q not in qualifiers]
                if bad:
                    err(f"qualifiers non autorisés : {bad}")
            elif quals is not None:
                err("link.qualifiers doit être une liste")

            status = need(link, "status", "link")
            enum(status, self.STATUSES, "link.status")
            enum(need(link, "tone", "link"), self.TONES, "link.tone")

            cl = need(link, "closeness", "link")
            if cl is not None and (isinstance(cl, bool) or not isinstance(cl, int) or not 1 <= cl <= 5):
                err(f"link.closeness doit être un entier de 1 à 5 : {cl!r}")

            start = need(link, "start", "link")
            if start is not None:
                m = self.START_RE.match(start) if isinstance(start, str) else None
                if not m:
                    err(f"link.start invalide : {start!r} (AAAA ou AAAA-MM)")
                else:
                    if int(m.group(1)) > period_end_year:
                        err(f"link.start {start} postérieure à la fin de période")
                    rs = exp.get("relation_start_date")
                    if rs and str(rs)[:len(start)] != start and str(rs)[:4] != start[:4]:
                        warn(f"link.start {start} différent de relation_start_date {rs}")
            if not str(link.get("origin") or "").strip():
                err("link.origin vide")

            # adresse
            addr = need(link, "address", "link")
            for side in ("owner_to_person", "person_to_owner"):
                a = need(addr, side, "link.address") if addr is not None else None
                if a is None:
                    continue
                if not str(a.get("form") or "").strip():
                    err(f"address.{side}.form vide")
                enum(a.get("pronoun"), self.PRONOUNS, f"address.{side}.pronoun")

            # ---------- shared_context ----------
            sc = need(link, "shared_context", "link")
            rec = sens = []
            if sc is not None:
                if not str(sc.get("summary") or "").strip():
                    err("shared_context.summary vide")
                rec = sc.get("recurring_topics", [])
                sens = sc.get("sensitive_topics", [])
                for name_, lst in (("recurring_topics", rec), ("sensitive_topics", sens)):
                    if not isinstance(lst, list):
                        err(f"{name_} doit être une liste")
                        continue
                    if len(lst) > 3:
                        err(f"{name_}: plus de 3 valeurs")
                    bad = [t for t in lst if t not in topics]
                    if bad:
                        err(f"{name_} non autorisés : {bad}")
                if isinstance(rec, list) and isinstance(sens, list) and set(rec) & set(sens):
                    err(f"topics à la fois récurrents et sensibles : {sorted(set(rec) & set(sens))}")
                meet = need(sc, "meeting", "shared_context")
                if meet is not None:
                    enum(meet.get("frequency"), self.FREQUENCIES, "meeting.frequency")
                    if not isinstance(meet.get("place"), str):
                        err("meeting.place doit être une chaîne")

            # ---------- communication ----------
            comm = need(c, "communication", "") if False else (link.get("communication") or c.get("communication"))
            channels_used = set()
            if not isinstance(comm, dict):
                err("communication manquant")
            else:
                chans = comm.get("channels")
                if not isinstance(chans, list) or not chans:
                    err("communication.channels doit être une liste non vide")
                    chans = []
                for ch in chans:
                    if not isinstance(ch, dict):
                        err("élément de channels invalide")
                        continue
                    enum(ch.get("channel"), self.CHANNELS, "channel")
                    enum(ch.get("frequency"), self.FREQUENCIES, "channel.frequency")
                    channels_used.add(ch.get("channel"))
                if len([ch for ch in chans if isinstance(ch, dict)]) != len(channels_used):
                    err("canal en doublon")
                if "NONE" in channels_used and len(channels_used) > 1:
                    err("NONE ne peut pas être combiné à un autre canal")
                if allowed_channels is not None:
                    bad = channels_used - allowed_channels - {"NONE"}
                    if bad:
                        err(f"canaux non plausibles pour l'époque ou la machine : {sorted(bad)}")

                needed = comm.get("contact_details_needed", [])
                if not isinstance(needed, list):
                    err("contact_details_needed doit être une liste")
                    needed = []
                bad = [n for n in needed if n not in self.CONTACT_DETAILS]
                if bad:
                    err(f"contact_details_needed invalides : {bad}")
                for chn in channels_used:
                    req = self.CHANNEL_NEEDS.get(chn)
                    if req and req not in needed:
                        warn(f"canal {chn} sans {req} dans contact_details_needed")

            # ---------- computer ----------
            comp = c.get("computer") or link.get("computer")
            if not isinstance(comp, dict):
                err("computer manquant")
                importance = None
            else:
                importance = comp.get("importance")
                enum(importance, self.IMPORTANCES, "computer.importance")
                docs = comp.get("document_types", [])
                if not isinstance(docs, list):
                    err("document_types doit être une liste")
                    docs = []
                bad = [d for d in docs if d not in document_types]
                if bad:
                    err(f"document_types non autorisés : {bad}")
                if len(docs) != len(set(docs)):
                    err("document_types en doublon")
                if importance in self.DOC_COUNT:
                    lo, hi = self.DOC_COUNT[importance]
                    if not lo <= len(docs) <= hi:
                        err(f"{len(docs)} document_types pour importance {importance} ({lo} à {hi} attendus)")
                role = comp.get("machine_role")
                if role is not None and role not in machine_roles:
                    err(f"machine_role invalide : {role!r}")
                if importance == "NONE" and role not in (None, "NONE"):
                    warn("importance NONE mais machine_role renseigné")

            # ---------- règles de cohérence ----------
            if status == "DECEASED":
                if channels_used - {"NONE"}:
                    err("DECEASED : seul le canal NONE est autorisé")
                if importance not in (None, "NONE", "RARE"):
                    err("DECEASED : importance doit être NONE ou RARE")
            elif status in ("BROKEN", "ESTRANGED") and importance == "MAJOR":
                warn(f"statut {status} avec importance MAJOR")
            if isinstance(by, int) and by <= period_end_year - 100 and status != "DECEASED":
                warn(f"né(e) en {by} mais statut {status}")
            if exp.get("relation_end_date") and status == "ACTIVE":
                warn("relation_end_date renseignée mais statut ACTIVE")
            if channels_used == {"NONE"} and isinstance(cl, int) and cl >= 4 and status != "DECEASED":
                warn("proximité forte mais aucun canal de communication")

        return errors, warnings