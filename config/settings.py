"""
Nastavitve projekta config.

Datoteko je ustvaril ukaz 'django-admin startproject' (Django 6.0.11).

Opis vseh nastavitev:
https://docs.djangoproject.com/en/6.0/topics/settings/
https://docs.djangoproject.com/en/6.0/ref/settings/
"""

import os
from pathlib import Path

# Poti v projektu sestavljamo tako: BASE_DIR / 'podmapa'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Nastavitve za razvoj, za produkcijo niso primerne.
# Glej https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# POZOR: skrivni ključ za produkcijo ne sme priti v repozitorij.
# Skrivni ključ beremo iz okolja; privzeta vrednost je samo za lokalni razvoj.
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-samo-za-lokalni-razvoj-zamenjaj-v-produkciji',
)

# POZOR: v produkciji mora biti DEBUG izklopljen.
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']


# Aplikacije

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'klub',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Podatkovna baza
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Preverjanje gesel
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Jezik in čas
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'sl'

TIME_ZONE = 'Europe/Ljubljana'

USE_I18N = True

USE_TZ = True


# Statične datoteke (CSS, slike)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'


# Prijava in odjava
# https://docs.djangoproject.com/en/6.0/topics/auth/default/#module-django.contrib.auth.views

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'klub:program'
LOGOUT_REDIRECT_URL = 'klub:program'
