# qualifiers : 
DOCUMENT_CATEGORIES = {
    "CORRESPONDENCE": {
        "LETTER",              # courrier personnel ou formel
        "EMAIL_THREAD",        # échange de courriels
        "CHAT_LOG",            # historique de messagerie instantanée / forum
        "GREETING_CARD",       # carte de voeux, faire-part, invitation
        "FAX",                 # télécopie envoyée ou reçue
        "ADDRESS_ENTRY",       # fiche de carnet d'adresses
        "MAILING_LIST",        # liste de diffusion, étiquettes d'adresses
    },
    "ADMINISTRATIVE": {
        "FORM",                # formulaire rempli
        "CONTRACT",            # contrat, bail, convention
        "INVOICE",             # facture, devis
        "RECEIPT",             # reçu, ticket, preuve de paiement
        "CERTIFICATE",         # attestation, certificat
        "TAX_DOCUMENT",        # déclaration, avis d'imposition
        "INSURANCE_DOCUMENT",  # dossier d'assurance, sinistre
        "OFFICIAL_LETTER",     # courrier d'administration ou de commune
    },
    "FINANCIAL": {
        "BUDGET_SHEET",        # budget, suivi de dépenses
        "ACCOUNTING_SHEET",    # comptabilité d'une activité ou d'une association
        "LOAN_FILE",           # prêt, remboursement
        "PAYSLIP",             # fiche de paie
        "STOCK_LIST",          # inventaire, liste de stock
    },
    "PROFESSIONAL": {
        "REPORT",              # rapport, compte rendu, procès-verbal
        "PRESENTATION",        # exposé, diaporama
        "SPEECH_TEXT",         # discours, homélie, toast, texte de cérémonie
        "MEETING_NOTES",       # notes de réunion
        "PROJECT_FILE",        # plan, planning, cahier des charges
        "CLIENT_FILE",         # fiche client, dossier suivi
        "PRICE_LIST",          # tarifs, catalogue
        "TIMETABLE",           # planning, horaire de service, agenda
        "CV",                  # curriculum vitae, lettre de motivation
    },
    "EDUCATION": {
        "COURSE_NOTES",        # notes de cours
        "ASSIGNMENT",          # devoir, travail, mémoire
        "EXERCISE_SHEET",      # exercices, corrigés
        "REFERENCE_TEXT",      # extrait de livre, article recopié, citation
    },
    "PERSONAL": {
        "NOTES",               # notes libres sur la personne
        "DIARY",               # journal intime, carnet
        "POEM_OR_STORY",       # texte littéraire, poème, récit
        "LIST",                # liste de courses, de tâches, de cadeaux
        "RECIPE",              # recette
        "MEDICAL_NOTE",        # rendez-vous, ordonnance, suivi de santé
        "FAMILY_TREE",         # généalogie
        "TRAVEL_PLAN",         # itinéraire, horaires, réservations
        "COLLECTION_CATALOG",  # inventaire de collection
        "HOBBY_FILE",          # fiche liée à un loisir (jardin, pêche, musique…)
        "WILL_OR_LEGACY",      # testament, volontés, partage
    },
    "MEDIA": {
        "PHOTO",               # image numérisée ou d'appareil photo numérique
        "DRAWING",             # dessin fait dans Paint ou similaire
        "SCANNED_DOCUMENT",    # document numérisé
        "AUDIO_FILE",          # son, musique
        "VIDEO_FILE",          # vidéo
    },
    "TECHNICAL": {
        "INSTALLER",           # programme, pilote, utilitaire reçu ou donné
        "FLOPPY_BACKUP",       # sauvegarde sur disquette ou support externe
        "GAME_FILE",           # jeu, sauvegarde de jeu
        "WEB_BOOKMARKS",       # favoris, pages enregistrées
        "MACRO_OR_TEMPLATE",   # modèle de document, macro
        "DATABASE_FILE",       # base de données personnelle
    },
}

LINK_REGISTRY = {
    # code: label, description, qualifiers, catégories de documents, écart d'âge (année de naissance du contact - celle du propriétaire), nom de famille partagé
    "FATHER":   {"label": "père", "desc": "père de la personne principale", "inverse": ["CHILD"],
                 "qualifiers": ["BIOLOGICAL", "ADOPTIVE", "STEP"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "FINANCIAL", "ADMINISTRATIVE", "MEDIA"},
                 "age": (-45, -18), "surname": True},
    "MOTHER":   {"label": "mère", "desc": "mère de la personne principale", "inverse": ["CHILD"],
                 "qualifiers": ["BIOLOGICAL", "ADOPTIVE", "STEP"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "FINANCIAL", "ADMINISTRATIVE", "MEDIA"},
                 "age": (-42, -16), "surname": False},
    "SPOUSE":   {"label": "conjoint(e)", "desc": "époux ou épouse de la personne principale", "inverse": ["SPOUSE"],
                 "qualifiers": ["CURRENT", "FORMER", "WIDOWED"],
                 "categories": set(DOCUMENT_CATEGORIES) - {"EDUCATION"},
                 "age": (-12, 12), "surname": False},
    "PARTNER":  {"label": "partenaire", "desc": "compagnon ou compagne, hors mariage", "inverse": ["PARTNER"],
                 "qualifiers": ["CURRENT", "FORMER", "COHABITING"],
                 "categories": set(DOCUMENT_CATEGORIES) - {"EDUCATION"},
                 "age": (-12, 12), "surname": False},
    "CHILD":    {"label": "enfant", "desc": "fils ou fille de la personne principale", "inverse": ["FATHER", "MOTHER"],
                 "qualifiers": ["BIOLOGICAL", "ADOPTIVE", "STEP", "ADULT", "MINOR"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "MEDIA", "EDUCATION", "TECHNICAL", "FINANCIAL"},
                 "age": (18, 45), "surname": True},
    "SIBLING":  {"label": "frère ou soeur", "desc": "frère ou sœur de la personne principale", "inverse": ["SIBLING"],
                 "qualifiers": ["FULL", "HALF", "STEP", "ELDER", "YOUNGER"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "MEDIA", "TECHNICAL", "FINANCIAL"},
                 "age": (-12, 12), "surname": True},
    "GRANDPARENT": {"label": "grand-parent", "desc": "grand-père ou grand-mère", "inverse": ["GRANDCHILD"],
                 "qualifiers": ["PATERNAL", "MATERNAL"],
                 "categories": {"CORRESPONDENCE", "PERSONAL"},
                 "age": (-90, -45), "surname": False},
    "GRANDCHILD": { "label": "petit-enfant","desc": "Petit-fils ou petite-fille de la personne principale", "inverse": ["GRANDPARENT"],
                 "qualifiers": ["BIOLOGICAL","ADOPTIVE","STEP", "PATERNAL","MATERNAL","MINOR","ADULT"],
                 "categories": {"CORRESPONDENCE","PERSONAL","MEDIA","EDUCATION","FINANCIAL","ADMINISTRATIVE"},
                 "age": (30, 75), "surname": False},
    "OTHER_RELATIVE": {"label": "autre parent", "desc": "oncle, tante, cousin, neveu, beau-frère, etc.", "inverse": ["OTHER_RELATIVE"],
                 "qualifiers": ["UNCLE_AUNT", "COUSIN", "NEPHEW_NIECE", "IN_LAW", "GODPARENT", "GODCHILD"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "MEDIA"},
                 "age": (-40, 40), "surname": False},
    "FRIEND":   {"label": "ami", "desc": "ami proche ou de longue date", "inverse": ["FRIEND"],
                 "qualifiers": ["CHILDHOOD", "SCHOOL", "UNIVERSITY", "MILITARY", "WORK", "LEISURE", "NEIGHBORHOOD", "COMMUNITY", "ONLINE"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "MEDIA", "TECHNICAL"},
                 "age": (-15, 15), "surname": False},
    "NEIGHBOR": {"label": "voisin", "desc": "personne habitant à proximité", "inverse": ["NEIGHBOR"],
                 "qualifiers": ["NEXT_DOOR", "SAME_STREET", "SAME_BUILDING", "FORMER"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "ADMINISTRATIVE"},
                 "age": (-30, 30), "surname": False},
    "COLLEAGUE": {"label": "collègue", "desc": "personne travaillant avec la personne principale", "inverse": ["COLLEAGUE"],
                 "qualifiers": ["SAME_TEAM", "SAME_ORGANIZATION", "OTHER_ORGANIZATION", "SUPERIOR", "SUBORDINATE", "FORMER", "VOLUNTEER"],
                 "categories": {"CORRESPONDENCE", "PROFESSIONAL", "ADMINISTRATIVE", "TECHNICAL"},
                 "age": (-25, 25), "surname": False},
    "CLIENT_OR_PROVIDER": {"label": "client ou fournisseur", "desc": "relation commerciale", "inverse": ["CLIENT_OR_PROVIDER"],
                 "qualifiers": ["CLIENT", "SUPPLIER", "CONTRACTOR", "LANDLORD", "TENANT"],
                 "categories": {"CORRESPONDENCE", "PROFESSIONAL", "ADMINISTRATIVE", "FINANCIAL"},
                 "age": (-30, 30), "surname": False},
    "TEACHER_OR_STUDENT": {"label": "enseignant ou élève", "desc": "relation d'enseignement", "inverse": ["TEACHER_OR_STUDENT"],
                 "qualifiers": ["TEACHER", "STUDENT", "MENTOR", "TRAINER"],
                 "categories": {"CORRESPONDENCE", "EDUCATION", "PERSONAL"},
                 "age": (-35, 35), "surname": False},
    "HEALTH_PROFESSIONAL": {"label": "médecin", "desc": "personne qui soigne ou suit la personne principale", "inverse": ["ACQUAINTANCE"],
                 "qualifiers": ["GENERAL_PRACTITIONER", "SPECIALIST", "DENTIST", "PHYSIOTHERAPIST", "PHARMACIST", "NURSE"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "ADMINISTRATIVE", "FINANCIAL"},
                 "age": (-25, 10), "surname": False},
    "ACQUAINTANCE": {"label": "connaissance", "desc": "relation occasionnelle, sans grande intimité", "inverse": ["ACQUAINTANCE"],
                 "qualifiers": ["COMMUNITY_MEMBER", "SHOPKEEPER", "CLUB_MEMBER", "ADMINISTRATION", "SERVICE_PROVIDER", "FAMILY_FRIEND", "FORMER_CLASSMATE"],
                 "categories": {"CORRESPONDENCE", "PERSONAL", "ADMINISTRATIVE"},
                 "age": (-30, 30), "surname": False},
}


TOPIC_CATEGORIES = {
    "PERSONAL": {
        "HEALTH",              # santé, maladie, soins
        "AGING",               # vieillissement, retraite, autonomie
        "MENTAL_WELLBEING",    # moral, stress, solitude
        "APPEARANCE",          # poids, look, vêtements
        "ADDICTION",           # alcool, tabac, jeu, drogues
    },
    "FAMILY_AND_LOVE": {
        "FAMILY",              # famille en général
        "RELATIONSHIP",        # couple, séparation, mariage
        "CHILDREN",            # enfants, petits-enfants
        "PARENTING",           # éducation, soucis avec les enfants
        "INHERITANCE",         # héritage, partage, testament
        "FAMILY_HISTORY",      # généalogie, souvenirs de famille
    },
    "LIFE_EVENTS": {
        "GRIEF",               # deuil, décès
        "CELEBRATIONS",        # mariage, baptême, anniversaire, fêtes
        "PAST_MEMORIES",       # souvenirs communs, vieux amis
        "MOVING",              # déménagement, changement de lieu
        "FUTURE_PLANS",        # projets, rêves
    },
    "WORK_AND_MONEY": {
        "WORK",                # métier, collègues, hiérarchie
        "CAREER",              # promotion, chômage, reconversion
        "UNEMPLOYMENT",        # recherche d'emploi
        "MONEY",               # budget, dépenses
        "DEBT",                # dettes, crédits, retards de paiement
        "TAXES_AND_ADMIN",     # impôts, démarches, papiers
        "INSURANCE",           # assurances, sinistres
        "BUSINESS",            # commerce, clients, affaires
        "PROPERTY",            # achat, vente, location, loyers
    },
    "EDUCATION_AND_BELIEFS": {
        "EDUCATION",           # études, école, formation
        "BELIEFS",             # religion, philosophie, spiritualité
        "POLITICS",            # opinions politiques, élections
        "SOCIAL_CAUSES",       # humanitaire, syndicat, militantisme
        "LAW_AND_JUSTICE",     # litiges, procès, police
    },
    "COMMUNITY": {
        "COMMUNITY",           # paroisse, club, association, syndicat
        "NEIGHBORHOOD",        # quartier, voisinage, nuisances
        "LOCAL_NEWS",          # actualité locale
        "LOCAL_HISTORY",       # histoire et traditions du lieu
        "NEWS",                # actualité nationale ou internationale
        "CONFLICT",            # dispute, rancune, brouille
        "SECRETS",             # confidences, choses cachées
    },
    "LEISURE": {
        "LEISURE",             # loisirs en général
        "SPORT",               # pratique ou spectateur
        "CULTURE",             # musique, cinéma, lecture, théâtre
        "TELEVISION_RADIO",    # émissions, feuilletons
        "FOOD",                # cuisine, recettes, restaurants
        "DRINK",               # bière, vin, café
        "NATURE_AND_GARDEN",   # jardin, chasse, pêche, balades
        "ANIMALS",             # animaux de compagnie ou d'élevage
        "COLLECTING",          # collections, brocantes
        "CRAFTS_AND_DIY",      # bricolage, couture, réparations
        "GAMES",               # jeux de société, cartes, jeux vidéo
        "TRAVEL",              # voyages, vacances, pèlerinages
        "VEHICLES",            # voiture, vélo, trains
    },
    "TECHNICAL": {
        "TECHNOLOGY",          # ordinateur, logiciels, pannes
        "INTERNET",            # courriel, sites, forums
        "PHONE_AND_GADGETS",   # téléphone, appareils électroniques
        "LOGISTICS",           # rendez-vous, horaires, organisation pratique
        "WEATHER",             # météo, saisons
    },
}

TOPICS = set().union(*TOPIC_CATEGORIES.values())          # 62 thèmes

MACHINE_ROLES = {
    "NONE":             "n'apparaît pas dans l'ordinateur",
    "ADDRESS_BOOK":     "simple fiche de coordonnées",
    "CORRESPONDENT":    "échange régulier de courriers ou de courriels",
    "SUBJECT":          "les documents parlent de la personne (dossiers, listes, notes)",
    "TECH_HELPER":      "aide à installer, utiliser ou réparer la machine",
    "TECH_PROVIDER":    "a fourni, vendu ou installé la machine, le modem ou le compte Internet",
    "FILE_SUPPLIER":    "donne des fichiers au propriétaire (disquettes, pièces jointes)",
    "FILE_RECIPIENT":   "reçoit des fichiers ou copies du propriétaire (disquettes, pièces jointes)",
    "PRINT_RECIPIENT":  "reçoit des impressions (bulletins, lettres, listes)",
    "COLLABORATOR":     "travaille avec le propriétaire sur des documents communs",
    "COMMISSIONER":     "demande des documents au propriétaire (courriers, comptes, textes)",
    "KNOWLEDGE_SOURCE": "source de modèles, de conseils ou de contenus",
    "GAME_PARTNER":     "partage des jeux ou des parties",
    "SHARED_USER":      "utilise aussi la machine du propriétaire",
    "BACKUP_HOLDER":    "garde une copie des sauvegardes ou des documents importants",
}


DOCUMENT_CATEGORIES = {
    "CORRESPONDENCE": {
        "LETTER",              # courrier personnel ou formel
        "EMAIL_THREAD",        # échange de courriels
        "CHAT_LOG",            # historique de messagerie instantanée / forum
        "GREETING_CARD",       # carte de voeux, faire-part, invitation
        "FAX",                 # télécopie envoyée ou reçue
        "ADDRESS_ENTRY",       # fiche de carnet d'adresses
        "MAILING_LIST",        # liste de diffusion, étiquettes d'adresses
    },
    "ADMINISTRATIVE": {
        "FORM",                # formulaire rempli
        "CONTRACT",            # contrat, bail, convention
        "INVOICE",             # facture, devis
        "RECEIPT",             # reçu, ticket, preuve de paiement
        "CERTIFICATE",         # attestation, certificat
        "TAX_DOCUMENT",        # déclaration, avis d'imposition
        "INSURANCE_DOCUMENT",  # dossier d'assurance, sinistre
        "OFFICIAL_LETTER",     # courrier d'administration ou de commune
    },
    "FINANCIAL": {
        "BUDGET_SHEET",        # budget, suivi de dépenses
        "ACCOUNTING_SHEET",    # comptabilité d'une activité ou d'une association
        "LOAN_FILE",           # prêt, remboursement
        "PAYSLIP",             # fiche de paie
        "STOCK_LIST",          # inventaire, liste de stock
    },
    "PROFESSIONAL": {
        "REPORT",              # rapport, compte rendu, procès-verbal
        "PRESENTATION",        # exposé, diaporama
        "SPEECH_TEXT",         # discours, homélie, toast, texte de cérémonie
        "MEETING_NOTES",       # notes de réunion
        "PROJECT_FILE",        # plan, planning, cahier des charges
        "CLIENT_FILE",         # fiche client, dossier suivi
        "PRICE_LIST",          # tarifs, catalogue
        "TIMETABLE",           # planning, horaire de service, agenda
        "CV",                  # curriculum vitae, lettre de motivation
    },
    "EDUCATION": {
        "COURSE_NOTES",        # notes de cours
        "ASSIGNMENT",          # devoir, travail, mémoire
        "EXERCISE_SHEET",      # exercices, corrigés
        "REFERENCE_TEXT",      # extrait de livre, article recopié, citation
    },
    "PERSONAL": {
        "NOTES",               # notes libres sur la personne
        "DIARY",               # journal intime, carnet
        "POEM_OR_STORY",       # texte littéraire, poème, récit
        "LIST",                # liste de courses, de tâches, de cadeaux
        "RECIPE",              # recette
        "MEDICAL_NOTE",        # rendez-vous, ordonnance, suivi de santé
        "FAMILY_TREE",         # généalogie
        "TRAVEL_PLAN",         # itinéraire, horaires, réservations
        "COLLECTION_CATALOG",  # inventaire de collection
        "HOBBY_FILE",          # fiche liée à un loisir (jardin, pêche, musique…)
        "WILL_OR_LEGACY",      # testament, volontés, partage
    },
    "MEDIA": {
        "PHOTO",               # image numérisée ou d'appareil photo numérique
        "DRAWING",             # dessin fait dans Paint ou similaire
        "SCANNED_DOCUMENT",    # document numérisé
        "AUDIO_FILE",          # son, musique
        "VIDEO_FILE",          # vidéo
    },
    "TECHNICAL": {
        "INSTALLER",           # programme, pilote, utilitaire reçu ou donné
        "FLOPPY_BACKUP",       # sauvegarde sur disquette ou support externe
        "GAME_FILE",           # jeu, sauvegarde de jeu
        "WEB_BOOKMARKS",       # favoris, pages enregistrées
        "MACRO_OR_TEMPLATE",   # modèle de document, macro
        "DATABASE_FILE",       # base de données personnelle
    },
}

DOCUMENT_TYPES = set().union(*DOCUMENT_CATEGORIES.values())