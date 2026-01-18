#importuri:
import mysql.connector  #biblioteca cu care Python se conecteaza la MySQL
from mysql.connector import Error

def get_con():
    return mysql.connector.connect(
        host="localhost",
        user="newuser_ap1",
        password="4ZhW88Op34bNop",
        database="ana",
        autocommit=False,
    )

def adaugaCladire(nume, idfacultate, idlocatie):
    con = get_con() #conexiunea catre baza de date
    cur = con.cursor() #obiectul care executa interogarile SQL
    try:
        cur.execute(
            "INSERT INTO cladiri(nume, idfacultate, idlocatie) VALUES (%s, %s, %s)",
            (nume, int(idfacultate), int(idlocatie)),
        )
        con.commit() #salvarea modificarilor
        return cur.lastrowid #returneaza id-ul cladirii inserate
    
    except Error as e:
        con.rollback() #anulare toate modificarile facut
        raise Exception("ExceptieSQL: Reactualizare nereusita; este posibil sa existe duplicate.") from e
    finally:
        cur.close()
        con.close()



def adaugaFacultate(nume, universitate, telefon):
    con = get_con()
    cur = con.cursor()
    try:
        cur.execute(
            "INSERT INTO facultati(nume, universitate, telefon) VALUES (%s, %s, %s)",
            (nume, universitate, telefon),
        )
        con.commit()
        return cur.lastrowid
    
    except Error as e:
        con.rollback()  
        raise Exception("ExceptieSQL: Reactualizare nereusita; este posibil sa existe duplicate.") from e
    finally:
        cur.close()
        con.close()


def adaugaLocatie(oras, strada, numar):
    con = get_con()
    cur = con.cursor()
    try:
        cur.execute(
            "INSERT INTO locatii(oras, strada, numar) VALUES (%s, %s, %s)",
            (oras, strada, numar),
        )
        con.commit()
        return cur.lastrowid
    
    except Error as e:
        con.rollback()
        raise Exception("ExceptieSQL: Reactualizare nereusita; este posibil sa existe duplicate.") from e
    finally:
        cur.close()
        con.close()



def vedeTabela(tabel):
    con = get_con()
    cur = con.cursor(dictionary=True)  
            #inregistrarile vor fi returnate ca un difctionar: 
            #{"idfacultate": 1, "nume": "ASE", ...}
    try:
        cur.execute(f"SELECT * FROM `{"ana"}`.`{tabel}`;")
        return cur.fetchall() #ia toate randurile si le returneaza ca lista de dictionare
    
    finally:
        cur.close()
        con.close()


def vedeCladiri():
    q = """
        SELECT
            c.idcladire,
            c.nume AS nume_cladire,
            c.idfacultate,
            f.nume AS nume_facultate,
            f.universitate,
            f.telefon AS telefon,
            c.idlocatie,
            l.oras, l.strada, l.numar
        FROM facultati f, locatii l, cladiri c
        WHERE f.idfacultate = c.idfacultate
          AND l.idlocatie = c.idlocatie;
    """
    con = get_con()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute(q)
        return cur.fetchall()
    finally:
        cur.close()
        con.close()


def stergeDateTabela(primaryKeys, tabela, dupaID):
    con = get_con()
    cur = con.cursor()
    try:
        sql = f"DELETE FROM `{tabela}` WHERE `{dupaID}` = %s"
        values = [(int(pk),) for pk in primaryKeys] #tuplu de chei primare ca numele

        cur.executemany(sql, values)
        con.commit()

        return cur.rowcount #returneaza numarul de randuri sterse
    except Error as e:
        con.rollback()
        raise Exception("ExceptieSQL: Stergere nereusita.") from e
    finally:
        cur.close()
        con.close()


def modificaTabela(tabela, IDTabela, ID, campuri, valori):
    #conditie preliminara:
    if not isinstance(campuri, list) or not isinstance(valori, list) or len(campuri) != len(valori):
        raise ValueError("campuri si valori trebuie sa fie liste de aceeasi lungime")

    con = get_con()
    cur = con.cursor()

    try:
        set_clause = ", ".join([f"`{c}` = %s" for c in campuri]) 
                    #pentru campuri = ["nume", "telefon"]
                    #set_clause devine: `nume` = %s, `telefon` = %s

        sql = f"UPDATE `{tabela}` SET {set_clause} WHERE `{IDTabela}` = %s"
        params = list(valori) + [int(ID)] #mai intai valorile si la sfarsit ID-ul
        cur.execute(sql, params)

        con.commit()
        return cur.rowcount #returneaza numarul de randuri actualizate
    
    except Error as e:
        con.rollback()
        raise Exception("ExceptieSQL: Reactualizare nereusita.") from e
    finally:
        cur.close()
        con.close()


def intoarceLinieDupaId(tabela, denumireId, ID):
    con = get_con()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute(f"SELECT * FROM `{tabela}` WHERE `{denumireId}` = %s;", (int(ID),))
        return cur.fetchall()
    
    finally:
        cur.close()
        con.close()


def intoarceCladireId(ID):
    q = """
        SELECT
            c.idcladire,
            c.nume AS nume_cladire,
            c.idfacultate,
            c.idlocatie,
            f.nume AS nume_facultate,
            f.universitate,
            l.oras, l.strada, l.numar
        FROM cladiri c, facultati f, locatii l
        WHERE c.idfacultate = f.idfacultate
          AND c.idlocatie = l.idlocatie
          AND c.idcladire = %s;
    """
    con = get_con()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute(q, (int(ID),))
        return cur.fetchall()
    finally:
        cur.close()
        con.close()
