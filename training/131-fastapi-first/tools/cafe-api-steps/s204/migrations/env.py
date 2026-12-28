from logging.config import fileConfig

from alembic import context

import tables
from db import engine

fileConfig(context.config.config_file_name)

with engine.connect() as connection:
    context.configure(
        connection=connection, target_metadata=tables.SQLModel.metadata
    )
    with context.begin_transaction():
        context.run_migrations()
