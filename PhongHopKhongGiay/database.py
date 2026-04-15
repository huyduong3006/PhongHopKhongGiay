import pyodbc
import pandas as pd

class database:
    def __init__(self, server, db, username, password):
        self.server = server
        self.db = db
        self.username = username
        self.password = password
        self.sql = None
        self.cursor = None
        self.conn = None

    def connect(self):
        self.conn = pyodbc.connect(
            f"DRIVER={{SQL Server}};SERVER={self.server};DATABASE={self.db};UID={self.username};PWD={self.password}",
            autocommit=False,
        )
        self.cursor = self.conn.cursor()

    def set_sql(self, sql):
        self.sql = sql

    def run(self):
        """
        Dùng cho UPDATE / DELETE / INSERT
        Không trả dữ liệu, chỉ trả số dòng bị ảnh hưởng.
        """
        try:
            self.cursor.execute(self.sql)
            n = self.cursor.rowcount
            self.conn.commit()
            return n if n is not None else 0
        except Exception as ex:
            print("RUN ERROR:", ex)
            self.conn.rollback()
            return -1

    def execute(self):
        """
        Dùng cho UPDATE / DELETE / INSERT không cần rowcount
        """
        try:
            self.cursor.execute(self.sql)
            self.conn.commit()
            return True
        except Exception as ex:
            print("EXECUTE ERROR:", ex)
            self.conn.rollback()
            return False

    def execute_return(self):
        """
        Dùng cho INSERT OUTPUT trả 1 dòng
        """
        try:
            self.cursor.execute(self.sql)
            result = self.cursor.fetchone()
            self.conn.commit()
            return result
        except Exception as ex:
            print("EXECUTE RETURN ERROR:", ex)
            self.conn.rollback()
            return None

    def fetchone(self):
        """
        SELECT 1 dòng
        """
        try:
            self.cursor.execute(self.sql)
            return self.cursor.fetchone()
        except Exception as ex:
            print("FETCHONE ERROR:", ex)
            return None

    def fetchall(self):
        """
        SELECT nhiều dòng
        """
        try:
            self.cursor.execute(self.sql)
            return self.cursor.fetchall()
        except Exception as ex:
            print("FETCHALL ERROR:", ex)
            return None
    def fetchall_params(self, sql, params):
        try:
            self.cursor.execute(sql, params)
            return self.cursor.fetchall()
        except Exception as ex:
            print("FETCHALL PARAMS ERROR:", ex)
            return None

    def read_sql(self):
        """
        Trả DataFrame
        """
        try:
            return pd.read_sql(self.sql, self.conn)
        except Exception as ex:
            print("READ_SQL ERROR:", ex)
            return None

    def execute_params(self, sql, params):
        """
        Dùng cho câu SQL có ? hoặc stored procedure
        """
        try:
            self.cursor.execute(sql, params)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as ex:
            print("EXECUTE PARAMS ERROR:", ex)
            self.conn.rollback()
            return -1

    def deconnect(self):
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
        except:
            pass
