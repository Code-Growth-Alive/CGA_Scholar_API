from .matching import BiometricMatcher

matcher = BiometricMatcher()


def extract_features(image_data):
    return matcher.extract(image_data)


def match_fingerprint(probe_template, template_list):
    return matcher.match(probe_template, template_list)
