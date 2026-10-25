# fingerprint_reader

Bibliothèque autonome d'extraction et de comparaison d'empreintes digitales.
Elle ne dépend d'aucun framework web ni de Django.

## Installation

```bash
pip install -r fingerprint_reader/requirements.txt
```

Les moteurs externes sont optionnels :

- NBIS : exécutables `mindtct` et `bozorth3` dans le `PATH` ;
- modules Python `mindtct`, `fingernet` ou `afis` exposant `extract`/`match`.

Sans moteur externe, le moteur intégré OpenCV/SIFT est utilisé.

## Utilisation

```python
from fingerprint_reader import BiometricMatcher
from fingerprint_reader.security import encrypt_template, decrypt_template

matcher = BiometricMatcher(config={
    "backend": "auto",
    "match_threshold": 0.30,
    "min_quality": 35,
    "demo_mode": False,
})

extracted = matcher.extract(image_bytes)
encrypted = encrypt_template(extracted["template_data"], key="secret")

result = matcher.match(
    decrypt_template(encrypted, key="secret"),
    [{"staff_id": 1, "template_data": extracted["template_data"]}],
)
print(result["match"], result["score"])
```

`BiometricMatcher(backend="nbis")` force un moteur précis. `describe()` expose
l'état des moteurs et les seuils actifs.

## Sécurité

Le chiffrement n'est activé que lorsqu'une clé est fournie explicitement.
Les valeurs non chiffrées restent lisibles par `decrypt_template`.
