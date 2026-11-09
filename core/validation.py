from django.utils import timezone
from rest_framework import serializers


def validate_school_year_open(school_year):
    if school_year and school_year.end_date < timezone.localdate():
        raise serializers.ValidationError(
            {"school_year": "Cette année scolaire est clôturée et ne peut plus être modifiée."}
        )
