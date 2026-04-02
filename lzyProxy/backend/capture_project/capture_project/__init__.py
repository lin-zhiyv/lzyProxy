import pymysql

# Use PyMySQL as MySQL driver
pymysql.install_as_MySQLdb()

# Monkey patch to bypass MySQL version check
import django.db.backends.mysql.base
from django.db.backends.mysql.base import DatabaseWrapper

original_init_connection_state = DatabaseWrapper.init_connection_state

def patched_init_connection_state(self):
    try:
        original_init_connection_state(self)
    except Exception as e:
        if "MySQL 8 or later is required" in str(e) or "MySQL 8.0.11 or later is required" in str(e):
            # Skip version check for MySQL 5.7
            pass
        else:
            raise

DatabaseWrapper.init_connection_state = patched_init_connection_state