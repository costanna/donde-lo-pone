import os

import psycopg


def conectar():
    return psycopg.connect(os.environ["DATABASE_URL"])
