"""Registre de moteurs biométriques et matching multi-backends.

Ordre de priorité automatique :
    NBIS MINDTCT (CLI) → module `mindtct` → FingerNet → afis → intégré (SIFT)

Le fallback par hash n'est utilisé qu'en mode démonstration explicite
(`demo_mode=True` dans la configuration) car il ne réalise pas de vraie
biométrie.
"""
import hashlib
import importlib
import importlib.util
import json
import logging
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import processing
from .exceptions import BackendUnavailable, BiometricError, InvalidImage, TemplateError

logger = logging.getLogger(__name__)

DEFAULT_CONFIG = {
    "backend": "auto",
    "match_threshold": 0.30,
    "nbis_threshold": 40,
    "min_quality": 35,
    "max_image_bytes": 5 * 1024 * 1024,
    "demo_mode": False,
}


class Backend:
    name = "base"

    def __init__(self, config=None):
        self.config = {**DEFAULT_CONFIG, **(config or {})}

    def available(self):
        return False

    def extract(self, image_bytes):
        raise BackendUnavailable(f"Moteur {self.name} indisponible.")

    def match(self, probe, gallery):
        raise BackendUnavailable(f"Moteur {self.name} indisponible.")


class NBISBackend(Backend):
    """NBIS MINDTCT/BOZORTH3 via les exécutables officiels."""

    name = "NBIS"
    TIMEOUT = 15

    def __init__(self, config=None):
        super().__init__(config)

    def available(self):
        return bool(shutil.which("mindtct") and shutil.which("bozorth3"))

    def _write_image(self, image_bytes, path):
        try:
            from io import BytesIO

            from PIL import Image

            with Image.open(BytesIO(image_bytes)) as image:
                image.convert("L").save(path, format="PNG")
        except Exception as exc:
            raise InvalidImage("Image illisible pour NBIS.") from exc

    def extract(self, image_bytes):
        if not self.available():
            raise BackendUnavailable("NBIS (mindtct/bozorth3) n'est pas installé.")
        with tempfile.TemporaryDirectory(prefix="nbis-") as tmp:
            image_path = Path(tmp) / "probe.png"
            output_base = Path(tmp) / "probe"
            self._write_image(image_bytes, image_path)
            try:
                subprocess.run(
                    ["mindtct", "-b", "-m1", str(image_path), str(output_base)],
                    check=True,
                    capture_output=True,
                    timeout=self.TIMEOUT,
                )
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                raise InvalidImage("MINDTCT n'a pas pu traiter cette empreinte.") from exc

            xyt = output_base.with_suffix(".xyt")
            if not xyt.exists():
                raise InvalidImage("MINDTCT n'a produit aucune minuties.")
            text = xyt.read_text(errors="ignore")
            count = sum(
                1
                for line in text.splitlines()
                if line.strip() and not line.strip().startswith("#")
            )
            template = {
                "version": 1,
                "backend": "NBIS",
                "xyt": text,
            }
            return template, None, count

    def match(self, probe, gallery):
        probe_xyt = probe.get("xyt") if isinstance(probe, dict) else None
        gallery_xyt = gallery.get("xyt") if isinstance(gallery, dict) else None
        if not probe_xyt or not gallery_xyt:
            return None, 0
        with tempfile.TemporaryDirectory(prefix="nbis-") as tmp:
            probe_path = Path(tmp) / "probe.xyt"
            gallery_path = Path(tmp) / "gallery.xyt"
            probe_path.write_text(probe_xyt)
            gallery_path.write_text(gallery_xyt)
            try:
                result = subprocess.run(
                    ["bozorth3", "-m1", str(probe_path), str(gallery_path)],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=self.TIMEOUT,
                )
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                return 0, 0
            scores = [
                int(token)
                for token in result.stdout.replace("\n", " ").split()
                if token.isdigit()
            ]
            raw = max(scores) if scores else 0
            threshold = int(self.config["nbis_threshold"])
            return {
                "score": round(min(raw / 100.0, 1.0), 4),
                "matches": raw,
                "matched": raw >= threshold,
                "threshold": threshold,
            }


class PythonModuleBackend(Backend):
    """Adaptateur best-effort pour paquets Python (`mindtct`, `fingernet`, `afis`)."""

    def __init__(self, name, module_name, config=None):
        super().__init__(config)
        self.name = name
        self.module_name = module_name
        self._module = None

    def _load(self):
        if self._module is None:
            self._module = importlib.import_module(self.module_name)
        return self._module

    def available(self):
        return importlib.util.find_spec(self.module_name) is not None

    @classmethod
    def _jsonable(cls, value):
        if hasattr(value, "tolist"):
            return value.tolist()
        if hasattr(value, "to_dict"):
            return value.to_dict()
        if isinstance(value, dict):
            return {str(key): cls._jsonable(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [cls._jsonable(item) for item in value]
        if isinstance(value, (str, int, float, bool, type(None))):
            return value
        return str(value)

    def extract(self, image_bytes):
        module = self._load()
        extractor = getattr(module, "extract", None) or getattr(module, "extract_minutiae", None)
        if not callable(extractor):
            raise BackendUnavailable(f"{self.module_name}.extract est introuvable.")
        result = extractor(image_bytes)
        template = {
            "version": 1,
            "backend": self.name,
            "payload": self._jsonable(result),
        }
        if isinstance(result, dict):
            quality = result.get("quality")
            count = result.get("count") or result.get("minutiae_count")
        else:
            quality = getattr(result, "quality", None)
            count = getattr(result, "count", None) or getattr(
                result, "minutiae_count", None
            )
        return template, quality, count

    def match(self, probe, gallery):
        module = self._load()
        matcher = getattr(module, "match", None) or getattr(module, "match_templates", None)
        if not callable(matcher):
            raise BackendUnavailable(f"{self.module_name}.match est introuvable.")
        probe_payload = probe.get("payload") if isinstance(probe, dict) else probe
        gallery_payload = gallery.get("payload") if isinstance(gallery, dict) else gallery
        result = matcher(probe_payload, gallery_payload)
        if isinstance(result, (int, float)):
            score = float(result)
            return {"score": score, "matched": score >= 0.5, "threshold": 0.5}
        if isinstance(result, dict):
            score = float(result.get("score", 0.0) or 0.0)
            matched = bool(result.get("match", result.get("matched", score >= 0.5)))
            return {"score": score, "matched": matched, "threshold": 0.5}
        raise TemplateError("Résultat de matching externe illisible.")


class BuiltinBackend(Backend):
    """Moteur intégré OpenCV/SIFT."""

    name = "BUILTIN"

    def __init__(self, config=None):
        super().__init__(config)

    def available(self):
        return processing.dependencies_available()

    def extract(self, image_bytes):
        template, quality, count = processing.extract_template(image_bytes)
        return template, quality, count

    def match(self, probe, gallery):
        score, matches = processing.match_templates(probe, gallery)
        if score is None:
            return None, 0
        threshold = float(self.config["match_threshold"])
        return {
            "score": score,
            "matches": matches,
            "matched": score >= threshold,
            "threshold": threshold,
        }


class BiometricMatcher:
    """Point d'entrée unique : extraction puis comparaison multi-backends."""

    def __init__(self, backend=None, config=None):
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        self.configured = backend or self.config["backend"]
        self.nbis = NBISBackend(self.config)
        self.modules = [
            PythonModuleBackend("MINDTCT", "mindtct", self.config),
            PythonModuleBackend("FINGERNET", "fingernet", self.config),
            PythonModuleBackend("AFIS", "afis", self.config),
        ]
        self.builtin = BuiltinBackend(self.config)

    # ------------------------------------------------------------------
    # Détection / diagnostic
    # ------------------------------------------------------------------

    def backends(self):
        result = {"NBIS": self.nbis.available()}
        for backend in self.modules:
            result[backend.name] = backend.available()
        result["BUILTIN"] = self.builtin.available()
        result["HASH_DEMO"] = bool(self.config["demo_mode"])
        return result

    def _ordered(self):
        mapping = {
            "nbis": [self.nbis],
            "builtin": [self.builtin],
        }
        for backend in self.modules:
            mapping[backend.name.lower()] = [backend]

        configured = (self.configured or "auto").lower()
        if configured != "auto":
            if configured not in mapping:
                raise BackendUnavailable(f"Moteur biométrique inconnu : {self.configured}")
            return mapping[configured]
        return [self.nbis, *self.modules, self.builtin]

    def describe(self):
        return {
            "configured_backend": self.configured,
            "demo_mode": bool(self.config["demo_mode"]),
            "backends": self.backends(),
            "thresholds": {
                "builtin": float(self.config["match_threshold"]),
                "nbis": int(self.config["nbis_threshold"]),
                "min_quality": int(self.config["min_quality"]),
            },
        }

    # ------------------------------------------------------------------
    # Extraction
    # ------------------------------------------------------------------

    def extract(self, image_bytes):
        max_bytes = int(self.config["max_image_bytes"])
        if len(image_bytes or b"") > max_bytes:
            raise InvalidImage(
                f"Image trop volumineuse (max {max_bytes // (1024 * 1024)} Mo)."
            )
        last_error = None
        for backend in self._ordered():
            if not backend.available():
                continue
            try:
                template, quality, count = backend.extract(image_bytes)
            except (InvalidImage, BackendUnavailable) as exc:
                if self.configured != "auto":
                    raise
                last_error = exc
                logger.warning("Extraction %s échouée: %s", backend.name, exc)
                continue
            except BiometricError as exc:
                last_error = exc
                logger.warning("Extraction %s échouée: %s", backend.name, exc)
                continue
            except Exception as exc:  # module externe instable
                last_error = TemplateError(str(exc))
                logger.exception("Extraction %s en erreur", backend.name)
                continue
            return {
                "template": template,
                "template_data": json.dumps(template),
                "algorithm": backend.name,
                "quality": quality,
                "minutiae_count": count,
            }

        if last_error:
            raise last_error
        raise BackendUnavailable(
            "Aucun moteur biométrique disponible. Installez "
            "opencv-python-headless, NBIS ou FingerNet."
        )

    # ------------------------------------------------------------------
    # Matching
    # ------------------------------------------------------------------

    @staticmethod
    def _as_template(value):
        if isinstance(value, str):
            try:
                return json.loads(value)
            except Exception:
                return {"hash": value}
        if isinstance(value, dict):
            if "template" in value and isinstance(value["template"], dict):
                return value["template"]
            if "template_data" in value:
                return BiometricMatcher._as_template(value["template_data"])
        return value

    @staticmethod
    def _backend_of(template):
        if not isinstance(template, dict):
            return "HASH"
        if template.get("backend"):
            return str(template["backend"]).upper()
        if template.get("keypoints") and template.get("descriptors"):
            return "BUILTIN"
        if template.get("xyt"):
            return "NBIS"
        if template.get("hash"):
            return "HASH"
        return "UNKNOWN"

    def _backend_instance(self, name):
        if name == "NBIS":
            return self.nbis
        if name == "BUILTIN":
            return self.builtin
        for backend in self.modules:
            if backend.name == name:
                return backend
        return None

    def _demo_hash(self, probe, gallery):
        if not self.config["demo_mode"]:
            return None
        probe_hash = self._hash_of(probe)
        gallery_hash = self._hash_of(gallery)
        if probe_hash and gallery_hash and probe_hash == gallery_hash:
            return {"score": 1.0, "matched": True, "threshold": 1.0}
        return {"score": 0.0, "matched": False, "threshold": 1.0}

    def _hash_of(self, value):
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except Exception:
                return value
        if isinstance(value, dict):
            if value.get("hash"):
                return value["hash"]
            for key in ("minutiae", "template_data"):
                if key in value:
                    found = self._hash_of(value[key])
                    if found:
                        return found
        return None

    def match(self, probe, gallery):
        probe_template = self._as_template(probe)
        probe_backend = self._backend_of(probe_template)
        best = None

        for item in gallery:
            raw = item.get("template_data") if isinstance(item, dict) else item
            template = self._as_template(raw)
            backend_name = self._backend_of(template)
            if backend_name == "HASH":
                outcome = self._demo_hash(probe_template, template)
            elif backend_name == probe_backend:
                backend = self._backend_instance(backend_name)
                if backend is None or not backend.available():
                    outcome = None
                else:
                    try:
                        result = backend.match(probe_template, template)
                        outcome = result[0] if isinstance(result, tuple) else result
                    except BiometricError as exc:
                        logger.warning("Matching %s échoué: %s", backend_name, exc)
                        outcome = None
                    except Exception:
                        logger.exception("Matching %s en erreur", backend_name)
                        outcome = None
            else:
                outcome = None
            if not outcome:
                continue
            candidate = {
                "score": round(float(outcome.get("score", 0.0)), 4),
                "matched": bool(outcome.get("matched")),
                "threshold": outcome.get("threshold"),
                "backend": backend_name,
                "staff_id": item.get("staff_id") if isinstance(item, dict) else None,
            }
            if best is None or (candidate["matched"], candidate["score"]) > (
                best["matched"],
                best["score"],
            ):
                best = candidate

        if best is None:
            return {
                "score": 0.0,
                "match": False,
                "staff_id": None,
                "backend": probe_backend,
            }
        return {
            "score": best["score"],
            "match": best["matched"],
            "staff_id": best["staff_id"],
            "backend": best["backend"],
            "threshold": best["threshold"],
        }


def hash_image(image_bytes):
    """Utilitaire de diagnostic (pas un gabarit biométrique)."""
    return hashlib.sha256(image_bytes).hexdigest()
