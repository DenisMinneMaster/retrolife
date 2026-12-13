"""Gestion du fichier de configuration de la machine cible (RETROLIFE)."""

import json
import re
import shutil
from pathlib import Path
from typing import Any


class MachineConfigError(Exception):
    """Erreur de lecture ou de validation du fichier de configuration."""


class MachineConfig:
    SUPPORTED_VERSIONS = {"1.0"}
    # Unités -> Ko
    _SIZE_FACTORS_KB = {"k": 1, "m": 1024, "g": 1024**2, "t": 1024**3}
    _DRIVE_KEY = re.compile(r"drive_([a-z])")

    def __init__(self, data: dict | None = None, path: str | Path | None = None):
        self.data: dict = data if data is not None else {}
        self.path: Path | None = Path(path) if path else None

    # ------------------------------------------------------------------
    # Lecture / écriture
    # ------------------------------------------------------------------
    @classmethod
    def load(cls, path: str | Path) -> "MachineConfig":
        path = Path(path)
        try:
            with path.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise MachineConfigError(f"Fichier introuvable : {path}")
        except json.JSONDecodeError as e:
            raise MachineConfigError(
                f"JSON invalide dans {path} (ligne {e.lineno}, colonne {e.colno}) : {e.msg}"
            )
        cfg = cls(data, path)
        errors = cfg.validate()
        if errors:
            raise MachineConfigError("Configuration invalide :\n- " + "\n- ".join(errors))
        return cfg

    def save(self, path: str | Path | None = None) -> None:
        target = Path(path) if path else self.path
        if target is None:
            raise MachineConfigError("Aucun chemin de destination.")
        errors = self.validate()
        if errors:
            raise MachineConfigError("Configuration invalide :\n- " + "\n- ".join(errors))
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        self.path = target

    def copy_to(self, dest: str | Path, overwrite: bool = False) -> Path:
        """Copie le fichier source tel quel (nécessite un fichier déjà enregistré)."""
        if self.path is None or not self.path.exists():
            raise MachineConfigError("Aucun fichier source à copier.")
        dest = Path(dest)
        if dest.is_dir():
            dest = dest / self.path.name
        if dest.exists() and not overwrite:
            raise MachineConfigError(f"La destination existe déjà : {dest}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.path, dest)
        return dest

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def validate(self) -> list[str]:
        errors: list[str] = []
        d = self.data

        version = d.get("schema_version")
        if version not in self.SUPPORTED_VERSIONS:
            errors.append(f"schema_version non supportée : {version!r}")

        machine = d.get("target_machine")
        if not isinstance(machine, dict):
            errors.append("target_machine manquant ou invalide")
        else:
            for key in ("cpu", "video", "sound", "os", "internet"):
                if not isinstance(machine.get(key), dict):
                    errors.append(f"target_machine.{key} manquant ou invalide")
            if "ram_mb" in machine and self._to_number(machine["ram_mb"]) is None:
                errors.append("target_machine.ram_mb doit être numérique")
            if machine.get("mouse") not in (True, False, None):
                errors.append("target_machine.mouse doit être true, false ou null")
            internet = machine.get("internet")
            if isinstance(internet, dict) and not isinstance(internet.get("enabled"), bool):
                errors.append("target_machine.internet.enabled doit être un booléen")

            hdd = machine.get("hdd")
            if hdd is not None:
                if not isinstance(hdd, dict):
                    errors.append("target_machine.hdd doit être un objet (drive_c, drive_d...)")
                else:
                    seen: set[str] = set()
                    for key, raw in hdd.items():
                        if key.startswith("_"):  # commentaire
                            continue
                        m = self._DRIVE_KEY.fullmatch(key)
                        if not m:
                            errors.append(f"target_machine.hdd.{key} : clé invalide (attendu drive_c, drive_d...)")
                            continue
                        seen.add(m.group(1))
                        if self._parse_size_kb(raw, "m") is None:
                            errors.append(f"target_machine.hdd.{key} : taille invalide ({raw!r})")
                    if not seen:
                        errors.append("target_machine.hdd doit contenir au moins un lecteur (drive_c...)")

        period = d.get("usage_period")
        if not isinstance(period, dict):
            errors.append("usage_period manquant ou invalide")
        else:
            start, end = period.get("start_year"), period.get("end_year")
            if not isinstance(start, int) or not isinstance(end, int):
                errors.append("usage_period.start_year et end_year doivent être des entiers")
            elif start > end:
                errors.append("usage_period.start_year postérieur à end_year")

        instructions = d.get("additional_instructions", [])
        if not isinstance(instructions, list) or not all(isinstance(i, str) for i in instructions):
            errors.append("additional_instructions doit être une liste de chaînes")

        return errors

    # ------------------------------------------------------------------
    # Description texte
    # ------------------------------------------------------------------
    def machine_summary(self) -> str:
        """Retourne un résumé technique synthétique de la machine cible."""
        m = self.machine
        parts = []

        # Processeur
        cpu = m.get("cpu", {})
        if cpu:
            family = cpu.get("family")
            model = cpu.get("model")
            frequency = self.cpu_frequency_mhz

            cpu_desc = " ".join(str(v) for v in (family, model) if v)
            if frequency is not None:
                cpu_desc += f", fréquence {frequency:g} MHz"

            if cpu_desc:
                parts.append(cpu_desc)

        # RAM
        if self.ram_mb is not None:
            parts.append(f"{self.ram_mb:g} Mo de RAM")

        # Vidéo
        video = m.get("video", {})
        if video:
            video_desc = video.get("model") or video.get("standard")
            if self.vram_kb is not None:
                video_desc = f"{video_desc or 'Carte vidéo'}, {self.vram_kb:g} Ko de mémoire vidéo"
            if video_desc:
                parts.append(video_desc)

        # Son
        sound = m.get("sound", {})
        sound_name = sound.get("model") or sound.get("card")
        if sound_name:
            parts.append(f"carte son {sound_name}")

        # Disques durs
        drives = self.drives_mb
        if drives:
            label = "disque dur" if len(drives) == 1 else "disques durs"
            listing = ", ".join(f"{letter}: {self._format_size_mb(mb)}" for letter, mb in drives.items())
            parts.append(f"{label} {listing}")


        # Système d'exploitation
        os_info = m.get("os", {})
        if os_info.get("name"):
            parts.append(f"OS : {os_info['name']}")

        # Internet
        internet = m.get("internet", {})
        if internet.get("enabled"):
            speed = self.speed_kbps
            if speed is not None:
                parts.append(f"Internet par modem {speed:g} Kbps")
            else:
                parts.append("connexion Internet")

        # Souris
        if self.mouse is True:
            parts.append("souris")
        elif self.mouse is False:
            parts.append("sans souris")

        return ", ".join(parts) + "."

    # ------------------------------------------------------------------
    # Tailles (Ko / Mo)
    # ------------------------------------------------------------------
    @classmethod
    def _parse_size_kb(cls, raw: Any, default_unit: str = "k") -> float | None:
        """Convertit '512k', '800mb', '2 Go', 512... en Ko.
        Sans unité, `default_unit` s'applique ('k' pour la VRAM, 'm' pour les disques)."""
        if raw is None or isinstance(raw, bool):
            return None
        if isinstance(raw, (int, float)):
            return float(raw) * cls._SIZE_FACTORS_KB[default_unit]
        m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(?:([kmgt])[ob]?)?\s*", str(raw).lower())
        if not m:
            return None
        value = float(m.group(1).replace(",", "."))
        return value * cls._SIZE_FACTORS_KB[m.group(2) or default_unit]

    @staticmethod
    def _format_size_mb(mb: float) -> str:
        return f"{mb / 1024:g} Go" if mb >= 1024 else f"{mb:g} Mo"
    
    # ------------------------------------------------------------------
    # Accès aux données
    # ------------------------------------------------------------------
    def get(self, dotted_path: str, default: Any = None) -> Any:
        """Ex. cfg.get('target_machine.cpu.family')."""
        node: Any = self.data
        for part in dotted_path.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def set(self, dotted_path: str, value: Any) -> None:
        """Ex. cfg.set('target_machine.mouse', False). Crée les niveaux manquants."""
        parts = dotted_path.split(".")
        node = self.data
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = value

    @property
    def machine(self) -> dict:
        return self.data.get("target_machine", {})

    @property
    def start_year(self) -> int:
        return self.data["usage_period"]["start_year"]

    @property
    def end_year(self) -> int:
        return self.data["usage_period"]["end_year"]

    @property
    def period_start(self) -> str:
        return f"{self.start_year}-01-01"

    @property
    def period_end(self) -> str:
        return f"{self.end_year}-12-31"

    @property
    def years(self) -> list[int]:
        return list(range(self.start_year, self.end_year + 1))

    @property
    def mouse(self) -> bool | None:
        return self.machine.get("mouse")

    @property
    def internet_enabled(self) -> bool:
        return bool(self.get("target_machine.internet.enabled", False))

    @property
    def instructions(self) -> list[str]:
        return list(self.data.get("additional_instructions", []))

    def add_instruction(self, text: str) -> None:
        self.data.setdefault("additional_instructions", []).append(text)

    # ------------------------------------------------------------------
    # Valeurs normalisées (le fichier mélange nombres et chaînes)
    # ------------------------------------------------------------------
    @property
    def cpu_frequency_mhz(self) -> float | None:
        return self._to_number(self.get("target_machine.cpu.frequency_mhz"))

    @property
    def ram_mb(self) -> float | None:
        return self._to_number(self.machine.get("ram_mb"))

    @property
    def speed_kbps(self) -> float | None:
        return self._to_number(self.get("target_machine.internet.speed_kbps"))

    @property
    def vram_kb(self) -> float | None:
        return self._parse_size_kb(self.get("target_machine.video.vram"), "k")

    @property
    def drives_mb(self) -> dict[str, float]:
        """{'C': 800.0, 'D': 2048.0, ...} trié par lettre (valeurs invalides ignorées)."""
        hdd = self.machine.get("hdd")
        if not isinstance(hdd, dict):
            return {}
        result: dict[str, float] = {}
        for key, raw in hdd.items():
            m = self._DRIVE_KEY.fullmatch(key)
            kb = self._parse_size_kb(raw, "m")
            if m and kb is not None:
                result[m.group(1).upper()] = kb / 1024
        return dict(sorted(result.items()))

    @property
    def hdd_total_mb(self) -> float | None:
        drives = self.drives_mb
        return sum(drives.values()) if drives else None

    @staticmethod
    def _to_number(value: Any) -> float | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return value
        if isinstance(value, str):
            try:
                return float(value.replace(",", "."))
            except ValueError:
                return None
        return None

    # ------------------------------------------------------------------
    # Export pour le prompt
    # ------------------------------------------------------------------
    @staticmethod
    def _strip_comments(node: Any) -> Any:
        """Retire récursivement les clés commençant par '_' (commentaires)."""
        if isinstance(node, dict):
            return {k: MachineConfig._strip_comments(v) for k, v in node.items() if not k.startswith("_")}
        if isinstance(node, list):
            return [MachineConfig._strip_comments(v) for v in node]
        return node

    def machine_json(self, keep_comments: bool = False) -> str:
        """Bloc target_machine prêt pour {{TARGET_MACHINE}}."""
        machine = self.machine if keep_comments else self._strip_comments(self.machine)
        return json.dumps(machine, indent=2, ensure_ascii=False)

    def instructions_text(self) -> str:
        """Liste à puces pour {{ADDITIONAL_INSTRUCTIONS}} ; 'Aucune.' si vide."""
        if not self.instructions:
            return "Aucune."
        return "\n".join(f"- {i}" for i in self.instructions)

    def prompt_variables(self) -> dict[str, str]:
        """Dictionnaire de placeholders à injecter dans le prompt."""
        return {
            "PERIODE_DEBUT": self.period_start,
            "PERIODE_FIN": self.period_end,
            "TARGET_MACHINE": self.machine_json(),
            "ADDITIONAL_INSTRUCTIONS": self.instructions_text(),
        }

    def render_prompt(self, template: str, extra: dict[str, str] | None = None) -> str:
        """Remplace les {{PLACEHOLDERS}} du template."""
        variables = {**self.prompt_variables(), **(extra or {})}
        for key, value in variables.items():
            template = template.replace("{{" + key + "}}", value)
        return template


if __name__ == "__main__":
    import sys

    cfg = MachineConfig.load(sys.argv[1] if len(sys.argv) > 1 else "machine.json")
    print("Période      :", cfg.period_start, "->", cfg.period_end)
    print("CPU (MHz)    :", cfg.cpu_frequency_mhz)
    print("VRAM (Ko)    :", cfg.vram_kb)
    print("Débit (kbps) :", cfg.speed_kbps)
    print("Souris       :", cfg.mouse)
    print(cfg.instructions_text())

