import os
from pathlib import Path
import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

def executar_sql(sql, parametros=()):
    variaveis = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    faltantes = [nome for nome in variaveis if not os.environ.get(nome)]
    if faltantes:
        raise RuntimeError(
            "Variáveis de ambiente ausentes: " + ", ".join(faltantes)
        )

    conexao = mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    cursor = None
    try:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute(sql, parametros)
        if sql.strip().upper().startswith("SELECT"):
            return cursor.fetchall()
        else:
            conexao.commit()
            return cursor.lastrowid
    finally:
        if cursor is not None:
            cursor.close()
        conexao.close()