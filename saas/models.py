from django.db import models
from django.contrib.auth.models import AbstractUser

class Plan(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class User(AbstractUser):
    sexe = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female')], null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)


class School(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='school_logos/', null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    owner = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='schools')


    def __str__(self):
        return self.name

    def get_owner_name(self):
        return self.owner.username if self.owner else "No owner assigned"

    def add_owner(self, owner):
        if owner and owner.role == 'admin':
            self.owner = owner
            self.save()
        else:
            raise ValueError("Invalid owner. Must be a user with role 'admin'.")
    def remove_owner(self):
        self.owner = None
        self.save()


class Subscription(models.Model):
    school = models.ForeignKey('School', on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey('Plan', on_delete=models.CASCADE, related_name='subscriptions')
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.school.name} - {self.plan.name}"

class Feature(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    plans = models.ManyToManyField('Plan', related_name='features')

    def __str__(self):
        return self.name

class SchoolYear(models.Model):
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    
    def __str__(self):
        return self.name