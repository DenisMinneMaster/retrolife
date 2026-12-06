
import json
from pathlib import Path
from dataclasses import dataclass, field
from enum import IntEnum

# ============================================================
# MODULE IMPORTS
# ============================================================

# from models.perso_life_modules.metadata import Metadata
# from models.perso_life_modules.identity import Identity
# from models.perso_life_modules.physical import Physical
# from models.perso_life_modules.origins import Origins
# from models.perso_life_modules.personality import Personality
# from models.perso_life_modules.beliefs import Beliefs
# from models.perso_life_modules.languages import Languages
# from models.perso_life_modules.residence import Residence
# from models.perso_life_modules.family import Family
# from models.perso_life_modules.relationships import Relationships
# from models.perso_life_modules.social_circle import SocialCircle
# from models.perso_life_modules.education import Education
# from models.perso_life_modules.professional_life import ProfessionalLife
# from models.perso_life_modules.financial_situation import FinancialSituation
# from models.perso_life_modules.health import Health
# from models.perso_life_modules.lifestyle import Lifestyle
# from models.perso_life_modules.interests import Interests
# from models.perso_life_modules.travel import Travel
# from models.perso_life_modules.administrative_life import AdministrativeLife
# from models.perso_life_modules.digital_profile import DigitalProfile
# from models.perso_life_modules.personality_constraints import PersonalityConstraints
from models.person_life_modules import (
    Metadata,
    Identity,
    Birth,
    Physical,
    Origins,
    Personality,
    Beliefs,
    Languages,
    Residence,
    Family,
    Relationships,
    SocialCircle,
    Education,
    ProfessionalLife,
    FinancialSituation,
    Health,
    Lifestyle,
    Interests,
    Travel,
    AdministrativeLife,
    DigitalProfile,
    PersonalityConstraints,
)

# ============================================================
# DESCRIPTION LEVEL
# ============================================================
class DescriptionLevel(IntEnum):
    MINIMAL = 1     # qui est-ce ?
    SHORT = 2       # + personnalité, métier, lieu de vie
    STANDARD = 3    # + famille, relations, études, langues, croyances...
    DETAILED = 4    # + santé, finances, lifestyle, loisirs, voyages...
    FULL = 5        # tous les modules


# Modules ajoutés à chaque niveau (cumulatif)
_LEVEL_MODULES = {
    DescriptionLevel.MINIMAL: ["identity", "physical"],
    DescriptionLevel.SHORT: ["personality", "professional_life", "residence"],
    DescriptionLevel.STANDARD: [
        "origins", "family", "relationships", "education",
        "languages", "beliefs", "personality_constraints",
    ],
    DescriptionLevel.DETAILED: [
        "social_circle", "health", "lifestyle", "interests",
        "financial_situation", "travel",
    ],
    DescriptionLevel.FULL: [
        "metadata", "administrative_life", "digital_profile",
    ],
}

# Ordre d'affichage (le même que dans ta classe)
_MODULE_ORDER = [
    "metadata", "identity", "physical", "origins", "personality", "beliefs",
    "languages", "residence", "family", "relationships", "social_circle",
    "education", "professional_life", "financial_situation", "health",
    "lifestyle", "interests", "travel", "administrative_life",
    "digital_profile", "personality_constraints",
]

# ============================================================
# PERSON LIFE
# ============================================================

@dataclass
class PersonLife:
    """
    Classe principale de gestion d'une personne RETROLIFE.

    Chaque module du profil est géré par une classe indépendante.

    La classe PersonLife assure :
        - Initialisation des modules
        - Accès aux modules
        - Import JSON
        - Export JSON
        - Chargement fichier
        - Sauvegarde fichier
    """

    # --------------------------------------------------------
    # MODULES
    # --------------------------------------------------------

    metadata: Metadata = field(default_factory=Metadata)
    identity: Identity = field(default_factory=Identity)
    physical: Physical = field(default_factory=Physical)
    origins: Origins = field(default_factory=Origins)
    personality: Personality = field(default_factory=Personality)
    beliefs: Beliefs = field(default_factory=Beliefs)
    languages: Languages = field(default_factory=Languages)
    residence: Residence = field(default_factory=Residence)
    family: Family = field(default_factory=Family)
    relationships: Relationships = field(default_factory=Relationships)
    social_circle: SocialCircle = field(default_factory=SocialCircle)
    education: Education = field(default_factory=Education)
    professional_life: ProfessionalLife = field(default_factory=ProfessionalLife)
    financial_situation: FinancialSituation = field(default_factory=FinancialSituation)
    health: Health = field(default_factory=Health)
    lifestyle: Lifestyle = field(default_factory=Lifestyle)
    interests: Interests = field(default_factory=Interests)
    travel: Travel = field(default_factory=Travel)
    administrative_life: AdministrativeLife = field(default_factory=AdministrativeLife)
    digital_profile: DigitalProfile = field(default_factory=DigitalProfile)
    personality_constraints: PersonalityConstraints = field(default_factory=PersonalityConstraints)

    # ========================================================
    # GETTERS / SETTERS
    # ========================================================

    @property
    def person_id(self) -> str:
        return self.identity.person_id

    def get_metadata(self):
        return self.metadata

    def set_metadata(self, value):
        self.metadata = value

    def get_identity(self):
        return self.identity

    def set_identity(self, value):
        self.identity = value

    def get_physical(self):
        return self.physical

    def set_physical(self, value):
        self.physical = value

    def get_origins(self):
        return self.origins

    def set_origins(self, value):
        self.origins = value

    def get_personality(self):
        return self.personality

    def set_personality(self, value):
        self.personality = value

    def get_beliefs(self):
        return self.beliefs

    def set_beliefs(self, value):
        self.beliefs = value

    def get_languages(self):
        return self.languages

    def set_languages(self, value):
        self.languages = value

    def get_residence(self):
        return self.residence

    def set_residence(self, value):
        self.residence = value

    def get_family(self):
        return self.family

    def set_family(self, value):
        self.family = value

    def get_relationships(self):
        return self.relationships

    def set_relationships(self, value):
        self.relationships = value

    def get_social_circle(self):
        return self.social_circle

    def set_social_circle(self, value):
        self.social_circle = value

    def get_education(self):
        return self.education

    def set_education(self, value):
        self.education = value

    def get_professional_life(self):
        return self.professional_life

    def set_professional_life(self, value):
        self.professional_life = value

    def get_financial_situation(self):
        return self.financial_situation

    def set_financial_situation(self, value):
        self.financial_situation = value

    def get_health(self):
        return self.health

    def set_health(self, value):
        self.health = value

    def get_lifestyle(self):
        return self.lifestyle

    def set_lifestyle(self, value):
        self.lifestyle = value

    def get_interests(self):
        return self.interests

    def set_interests(self, value):
        self.interests = value

    def get_travel(self):
        return self.travel

    def set_travel(self, value):
        self.travel = value

    def get_administrative_life(self):
        return self.administrative_life

    def set_administrative_life(self, value):
        self.administrative_life = value

    def get_digital_profile(self):
        return self.digital_profile

    def set_digital_profile(self, value):
        self.digital_profile = value

    def get_personality_constraints(self):
        return self.personality_constraints

    def set_personality_constraints(self, value):
        self.personality_constraints = value

    # ========================================================
    # IDENTIFICATION
    # ========================================================

    @property
    def person_id(self):
        return self.identity.person_id

    @person_id.setter
    def person_id(self, value):
        self.identity.person_id = value

    @property
    def full_name(self):
        return self.identity.full_name

    # ========================================================
    # JSON EXPORT
    # ========================================================

    def to_dict(self):
        """
        Convertit l'intégralité du profil en dictionnaire Python.
        Chaque module doit implémenter to_dict().
        """

        return {
            "metadata": self.metadata.to_dict(),
            "identity": self.identity.to_dict(),
            "physical": self.physical.to_dict(),
            "origins": self.origins.to_dict(),
            "personality": self.personality.to_dict(),
            "beliefs": self.beliefs.to_dict(),
            "languages": self.languages.to_dict(),
            "residence": self.residence.to_dict(),
            "family": self.family.to_dict(),
            "relationships": self.relationships.to_dict(),
            "social_circle": self.social_circle.to_dict(),
            "education": self.education.to_dict(),
            "professional_life": self.professional_life.to_dict(),
            "financial_situation": self.financial_situation.to_dict(),
            "health": self.health.to_dict(),
            "lifestyle": self.lifestyle.to_dict(),
            "interests": self.interests.to_dict(),
            "travel": self.travel.to_dict(),
            "administrative_life": self.administrative_life.to_dict(),
            "digital_profile": self.digital_profile.to_dict(),
            "personality_constraints": self.personality_constraints.to_dict()
        }

    # ========================================================
    # JSON IMPORT
    # ========================================================

    def load_from_dict(self, data: dict) -> None:
        """
        Initialise une instance PersonLife a partir d'un dictionnaire.
        Les sections absentes sont initialisees avec leurs valeurs
        par defaut.
        """

        if not isinstance(data, dict):
            raise TypeError("Les donnees PersonLife doivent etre un dictionnaire.")

        self.metadata = Metadata.from_dict(data.get("metadata") or {})
        self.identity = Identity.from_dict(data.get("identity") or {})
        self.physical = Physical.from_dict(data.get("physical") or {})
        self.origins = Origins.from_dict(data.get("origins") or {})
        self.personality = Personality.from_dict(data.get("personality") or {})
        self.beliefs = Beliefs.from_dict(data.get("beliefs") or {})
        self.languages = Languages.from_dict(data.get("languages") or {})
        self.residence = Residence.from_dict(data.get("residence") or {})
        self.family = Family.from_dict(data.get("family") or {})
        self.relationships = Relationships.from_dict(data.get("relationships") or {})
        self.social_circle = SocialCircle.from_dict(data.get("social_circle") or {})
        self.education = Education.from_dict(data.get("education") or {})
        self.professional_life = ProfessionalLife.from_dict(
            data.get("professional_life") or {}
        )
        self.financial_situation = FinancialSituation.from_dict(
            data.get("financial_situation") or {}
        )
        self.health = Health.from_dict(data.get("health") or {})
        self.lifestyle = Lifestyle.from_dict(data.get("lifestyle") or {})
        self.interests = Interests.from_dict(data.get("interests") or {})
        self.travel = Travel.from_dict(data.get("travel") or {})
        self.administrative_life = AdministrativeLife.from_dict(
            data.get("administrative_life") or {}
        )
        self.digital_profile = DigitalProfile.from_dict(
            data.get("digital_profile") or {}
        )
        self.personality_constraints = PersonalityConstraints.from_dict(
            data.get("personality_constraints") or {}
        )


    @classmethod
    def from_dict(cls, data):
        """
        NE PLUS UTILISER
        Construit une instance PersonLife à partir d'un dictionnaire.
        Les sections absentes sont initialisées avec leurs valeurs
        par défaut.
        """

        if not isinstance(data, dict):
            raise TypeError("Les données PersonLife doivent être un dictionnaire.")

        return cls(
            metadata=Metadata.from_dict(data.get("metadata") or {}),
            identity=Identity.from_dict(data.get("identity") or {}),
            physical=Physical.from_dict(data.get("physical") or {}),
            origins=Origins.from_dict(data.get("origins") or {}),
            personality=Personality.from_dict(data.get("personality") or {}),
            beliefs=Beliefs.from_dict(data.get("beliefs") or {}),
            languages=Languages.from_dict(data.get("languages") or {}),
            residence=Residence.from_dict(data.get("residence") or {}),
            family=Family.from_dict(data.get("family") or {}),
            relationships=Relationships.from_dict(data.get("relationships") or {}),
            social_circle=SocialCircle.from_dict(data.get("social_circle") or {}),
            education=Education.from_dict(data.get("education") or {}),
            professional_life=ProfessionalLife.from_dict(
                data.get("professional_life") or {}
            ),
            financial_situation=FinancialSituation.from_dict(
                data.get("financial_situation") or {}
            ),
            health=Health.from_dict(data.get("health") or {}),
            lifestyle=Lifestyle.from_dict(data.get("lifestyle") or {}),
            interests=Interests.from_dict(data.get("interests") or {}),
            travel=Travel.from_dict(data.get("travel") or {}),
            administrative_life=AdministrativeLife.from_dict(
                data.get("administrative_life") or {}
            ),
            digital_profile=DigitalProfile.from_dict(
                data.get("digital_profile") or {}
            ),
            personality_constraints=PersonalityConstraints.from_dict(
                data.get("personality_constraints") or {}
            )
        )

    # ========================================================
    # JSON STRING
    # ========================================================

    def to_json(self, indent=2):
        """
        Retourne le profil complet sous forme de chaîne JSON.
        """

        return json.dumps(
            self.to_dict(),
            indent=indent,
            ensure_ascii=False
        )

    @classmethod
    def from_json(cls, json_string):
        """
        Crée un profil à partir d'une chaîne JSON.
        """

        data = json.loads(json_string)

        return cls.from_dict(data)

    # ========================================================
    # SAVE FILE
    # ========================================================

    def savefile(self, filename, indent=2):
        """
        Sauvegarde le profil dans un fichier JSON.

        Le répertoire est créé automatiquement si nécessaire.
        """

        path = Path(filename)

        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                self.to_dict(),
                file,
                indent=indent,
                ensure_ascii=False
            )

        return True

    # ========================================================
    # LOAD FILE
    # ========================================================

    @classmethod
    def loadfile(cls, filename) :
        """
        Charge un profil JSON et retourne une instance PersonLife.
        """

        path = Path(filename)

        if not path.exists():
            raise FileNotFoundError(f"Fichier PersonLife introuvable : {path}")
            return False

        if not path.is_file():
            raise ValueError(f"Le chemin indiqué n'est pas un fichier : {path}")
            return False

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(f"Fichier JSON invalide : {error}") from error
            return False

        #self.load_from_dict(data)
        #return True
        return cls.from_dict(data)
        

    # ========================================================
    # VALIDATION BASIQUE
    # ========================================================

    def validate(self):
        """
        Effectue quelques vérifications générales du profil.
        Retourne une liste d'erreurs.
        """

        errors = []

        if not self.identity.person_id:
            errors.append("person_id est obligatoire.")

        if not isinstance(self.identity.middle_names, list):
            errors.append("identity.middle_names doit être une liste.")

        if not isinstance(self.identity.nationality, list):
            errors.append("identity.nationality doit être une liste.")

        return errors

    # ========================================================
    # REPRESENTATION
    # ========================================================

    def get_description(self, level=DescriptionLevel.STANDARD, include_empty=False, separator="\n\n") -> str:
        """
        Retourne une description textuelle selon le niveau de détail.

        level : DescriptionLevel, entier 1-5 ou nom ("short", "full"...)
        """
        if isinstance(level, str):
            level = DescriptionLevel[level.upper()]
        level = DescriptionLevel(level)

        # Modules cumulés jusqu'au niveau demandé
        wanted = set()
        for lvl, names in _LEVEL_MODULES.items():
            if lvl <= level:
                wanted.update(names)

        parts = []
        for name in _MODULE_ORDER:
            if name not in wanted:
                continue
            module = getattr(self, name, None)
            if module is None:
                continue
            text = module.get_description(include_empty=include_empty)
            if text:
                parts.append(text)

        return separator.join(parts)

    def get_full_description(self, include_empty=False):
        return self.get_description(DescriptionLevel.FULL, include_empty)

    #def get_full_description(self, include_empty=False):
    #    """
    #    Génère une description complète de la personne
    #    en regroupant tous les modules RETROLIFE.
    #    """
    #
    #    modules = [
    #        self.metadata,
    #        self.identity,
    #        self.physical,
    #        self.origins,
    #        self.personality,
    #        self.beliefs,
    #        self.languages,
    #        self.residence,
    #        self.family,
    #        self.relationships,
    #        self.social_circle,
    #        self.education,
    #        self.professional_life,
    #        self.financial_situation,
    #        self.health,
    #        self.lifestyle,
    #        self.interests,
    #        self.travel,
    #        self.administrative_life,
    #        self.digital_profile,
    #        self.personality_constraints
    #    ]
    #
    #    descriptions = []
    #
    #    for module in modules:
    #
    #        if module is None:
    #            continue
    #
    #        description = module.get_description(
    #            include_empty=include_empty
    #        )
    #
    #        if description:
    #           descriptions.append(description)
    #
    #    return "\n\n".join(descriptions)


    def __repr__(self):
        return (
            f"PersonLife("
            f"person_id='{self.person_id}', "
            f"full_name='{self.full_name}')"
        )

    def __str__(self):
        return (
            f"Personne : {self.full_name}\n"
            f"Identifiant : {self.person_id}"
        )
