from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_all_magazzini()->list[Magazzino]:
        conn=DBConnect.get_connection()
        if conn is None:
            print("Errore di connessione al database")
            return
        cursor = conn.cursor(dictionary=True)
        query="SELECT * FROM magazzino"
        result=[]
        try:
            cursor.execute(query)
            for row in cursor:
                m=Magazzino(**row)
                result.append(m)
        except Exception as e:
            print(f"Errore di connessione al database: {e}")
        finally:
            cursor.close()
            conn.close()
        return result

    @staticmethod
    def get_rotte_by_year(year) -> list[Rotta]:
        conn = DBConnect.get_connection()
        if conn is None:
            print("Errore di connessione al database")
            return
        cursor = conn.cursor(dictionary=True)
        query = """SELECT *
                FROM rotta r 
                WHERE anno<=%s"""
        result = []
        try:
            cursor.execute(query,(year,))
            for row in cursor:
                r = Rotta(**row)
                result.append(r)
        except Exception as e:
            print(f"Errore di connessione al database: {e}")
        finally:
            cursor.close()
            conn.close()
        return result