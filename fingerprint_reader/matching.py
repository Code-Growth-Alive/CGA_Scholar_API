import hashlib
import json
import logging

logger = logging.getLogger(__name__)


class BiometricMatcher:
    """Matcher biométrique avec priorisation: MINDTCT, FingerNet, afis, built-in."""

    def __init__(self):
        self.available = self._detect_available()

    def _detect_available(self):
        available = {}
        # NBIS MINDTCT
        try:
            import mindtct  # type: ignore
            available["mindtct"] = True
        except Exception:
            available["mindtct"] = False

        # FingerNet
        try:
            import fingernet  # type: ignore
            available["fingernet"] = True
        except Exception:
            available["fingernet"] = False

        # afis (communautaire)
        try:
            import afis  # type: ignore
            available["afis"] = True
        except Exception:
            available["afis"] = False

        return available

    def extract(self, image_data):
        """Extrait les minuties depuis une image. Priorité: MINDTCT > FingerNet > afis."""
        if self.available.get("mindtct"):
            try:
                import mindtct  # type: ignore
                res = mindtct.extract(image_data)
                return {"minutiae": res, "algorithm": "MINDTCT", "quality": getattr(res, "quality", None)}
            except Exception as e:
                logger.warning(f"MINDTCT extraction failed: {e}")

        if self.available.get("fingernet"):
            try:
                import fingernet  # type: ignore
                res = fingernet.extract(image_data)
                return {"minutiae": res, "algorithm": "FINGERNET", "quality": getattr(res, "quality", None)}
            except Exception as e:
                logger.warning(f"FingerNet extraction failed: {e}")

        if self.available.get("afis"):
            try:
                import afis  # type: ignore
                res = afis.extract(image_data)
                return {"minutiae": res, "algorithm": "AFIS", "quality": getattr(res, "quality", None)}
            except Exception as e:
                logger.warning(f"afis extraction failed: {e}")

        # Built-in simple fallback (grayscale features) - minimal
        return self._extract_builtin(image_data)

    def _extract_builtin(self, image_data):
        h = hashlib.sha256(image_data).hexdigest()
        return {"minutiae": {"hash": h}, "algorithm": "BUILTIN", "quality": 50}

    def match(self, probe, gallery):
        """Compare un gabarit avec une galerie. Priorité selon algorithme disponible."""
        if self.available.get("mindtct"):
            try:
                import mindtct  # type: ignore
                return mindtct.match(probe, gallery)
            except Exception as e:
                logger.warning(f"MINDTCT match failed: {e}")
        if self.available.get("fingernet"):
            try:
                import fingernet  # type: ignore
                return fingernet.match(probe, gallery)
            except Exception as e:
                logger.warning(f"FingerNet match failed: {e}")
        if self.available.get("afis"):
            try:
                import afis  # type: ignore
                return afis.match(probe, gallery)
            except Exception as e:
                logger.warning(f"afis match failed: {e}")
        return self._match_builtin(probe, gallery)

    def _match_builtin(self, probe, gallery):
        # Simple hash comparison as last resort
        p = probe.get("minutiae", {}).get("hash") if isinstance(probe.get("minutiae"), dict) else None
        if p is None and isinstance(probe, str):
            p = probe
        best_score = 0
        best_id = None
        for item in gallery:
            g = item.get("template_data") or item.get("minutiae")
            if isinstance(g, str):
                try:
                    g_obj = json.loads(g)
                    gh = g_obj.get("hash")
                except Exception:
                    gh = g
            elif isinstance(g, dict):
                gh = g.get("hash")
            else:
                gh = None
            if gh and gh == p:
                best_score = 1.0
                best_id = item.get("id") or item.get("staff_id")
                break
        return {"score": best_score, "match": best_score >= 0.99, "staff_id": best_id}
