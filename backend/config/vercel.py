# Settings that are used only on Vercel, the test website. settings.py reads this file there.
# On Vercel there is no .env file. The values come from Settings > Environment Variables.

import os
from pathlib import Path

import pymysql

# Django expects mysqlclient. PyMySQL does the same job, so it takes its name and a version Django accepts.
pymysql.version_info = (2, 2, 8, 'final', 0)
pymysql.install_as_MySQLdb()

# The list of trusted https certificates. Its place is different on each Linux.
CERTIFICATES = next((path for path in (
    '/etc/pki/tls/certs/ca-bundle.crt',
    '/etc/ssl/certs/ca-certificates.crt',
    '/etc/ssl/cert.pem',
) if Path(path).exists()), None)


def hosts():
    """The addresses Vercel gave this website, for example coerr-sms.vercel.app."""
    names = ('VERCEL_URL', 'VERCEL_BRANCH_URL', 'VERCEL_PROJECT_PRODUCTION_URL')
    return [os.environ[name] for name in names if os.environ.get(name)]


def database(settings):
    """The same settings, changed for TiDB Cloud. The connection is always encrypted and checked."""
    if not CERTIFICATES:
        raise RuntimeError('No certificate list was found, so the database connection would not be safe.')
    return {
        **settings,
        'ENGINE': 'django_tidb',
        'OPTIONS': {**settings['OPTIONS'], 'ssl': {'ca': CERTIFICATES}},
        'CONN_MAX_AGE': 60,  # use a connection again, because making one is slow
        'CONN_HEALTH_CHECKS': True,
    }


# Vercel can run many copies of Django. They count login tries together in the database.
CACHES = {
    'default': {'BACKEND': 'django.core.cache.backends.db.DatabaseCache', 'LOCATION': 'django_cache'},
}
