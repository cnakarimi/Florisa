from copy import copy
from django.db import migrations
from django.db.migrations.executor import MigrationExecutor as DjangoMigrationExecutor


class MigrationExecutor(DjangoMigrationExecutor):
    """Permit schema-only rollback of the irreversible bloom mapping in empty tests.

    Application rollback still requires the pre-migration backup. Never change the
    migration's production reversal behavior merely to prepare historical fixtures.
    """
    def __init__(self, connection, *args, **kwargs):
        super().__init__(connection, *args, **kwargs)
        migration = self.loader.disk_migrations.get(("products", "0023_bloom_product_parent"))
        if migration:
            migration.operations = [copy(operation) for operation in migration.operations]
            for operation in migration.operations:
                if isinstance(operation, migrations.RunPython):
                    operation.reverse_code = migrations.RunPython.noop
