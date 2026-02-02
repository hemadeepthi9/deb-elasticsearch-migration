import logging
import traceback

import mysql.connector

from backend import settings


class MysqlDBConnection:
    """this class is for making the sql db connection and returning the conenction
    object if already exists"""

    conn = None
    DB_CONN = {}

    def __init__(self, db="default"):
        db_config = settings.DATABASES
        for db_type in db_config:
            db_settings = db_config[db_type]
            if db_settings.get("NAME") not in self.DB_CONN:
                self.DB_CONN[
                    db_settings.get("NAME")
                ] = mysql.connector.connect(
                    host=db_settings.get("HOST"),
                    user=db_settings.get("USER"),
                    password=db_settings.get("PASSWORD"),
                    database=db_settings.get("NAME"),
                    port=db_settings.get("PORT"),
                    autocommit=False,
                )
        self.db_conn = self.get_db_conn(settings.DATABASES.get(db).get("NAME"))
        self.cursor = self.db_conn.cursor()

    def get_db_conn(self, db):
        """returns the db connection obj if exists else error"""
        if self.DB_CONN.get(db) is None:
            raise NotImplementedError("Database not initialised")
        if not self.DB_CONN.get(db).is_connected():
            del self.DB_CONN[db]
            MysqlDBConnection()
        return self.DB_CONN.get(db)

    def close_db_conn(self, db):
        """returns the db connection obj if exists else error"""
        if self.DB_CONN.get(db) is None:
            raise NotImplementedError("Database not initialised")
        self.DB_CONN.get(db).cursor().close()
        self.DB_CONN.get(db).close()

    def dict_fetch_all(self, cursor):
        desc = cursor.description
        return [
            dict(zip([col[0] for col in desc], row))
            for row in cursor.fetchall()
        ]

    def database_fetch_operation(
        self, query, values=(), commit=False, return_all=False
    ):
        fetch_result = None
        try:
            self.cursor.execute(query, values)
            fetch_result = self.dict_fetch_all(self.cursor)
            if commit:
                self.db_conn.commit()

            if fetch_result:
                if return_all:
                    return fetch_result
                return fetch_result[0]

            return {}

        except Exception as e:
            logging.error(
                "Traceback = {} | Query = {}".format(
                    traceback.format_exc(), query
                )
            )
            raise e

    def database_bulk_operation(self, query, data=[], commit=False):
        try:
            if data:
                self.cursor.executemany(query, data)
            if commit:
                self.db_conn.commit()

        except Exception as e:
            logging.error(
                "Traceback = {} | Query = {}".format(
                    traceback.format_exc(), query
                )
            )
            raise e

    def database_insert_operation(self, query, values=(), commit=False):
        try:
            self.cursor.execute(query, values)
            if commit:
                self.db_conn.commit()
            return self.cursor.lastrowid

        except Exception as e:
            logging.error(
                "Traceback = {} | Query = {}".format(
                    traceback.format_exc(), query
                )
            )
            raise e

    def database_update_operation(self, query, values=(), commit=False):
        try:
            if values:
                self.cursor.execute(query, values)
            else:
                self.cursor.execute(query)
            if commit:
                self.db_conn.commit()

        except Exception as e:
            logging.error(
                "Traceback = {} | Query = {}".format(
                    traceback.format_exc(), query
                )
            )
            raise e
