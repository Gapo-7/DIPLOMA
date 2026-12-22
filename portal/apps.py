from django.apps import AppConfig
from django.db.backends.signals import connection_created


def sqlite_unicode_lower(sender, connection, **kwargs):
    if connection.vendor == "sqlite":
        connection.connection.create_function("LOWER", 1, lambda value: value.lower() if isinstance(value, str) else None, deterministic=True)


class PortalConfig(AppConfig):
    name = "portal"

    def ready(self):
        connection_created.connect(sqlite_unicode_lower, dispatch_uid="portal.sqlite_unicode_lower")
