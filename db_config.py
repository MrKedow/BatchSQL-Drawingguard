import configparser
import sqlite3
import pymssql  # 用于连接 SQL Server，需 pip install pymssql

def get_connection():
    cfg = configparser.ConfigParser()
    cfg.read('config.ini', encoding='utf-8')
    db_type = cfg['database']['type']

    if db_type == 'sqlite':
        path = cfg['database'].get('sqlite_path', 'drawing.db')
        return sqlite3.connect(path)
    elif db_type == 'sqlserver':
        conn = pymssql.connect(
            server=cfg['database']['host'],
            port=cfg['database'].getint('port', 1433),
            user=cfg['database']['username'],
            password=cfg['database']['password'],
            database=cfg['database']['database']
        )
        return conn
    else:
        raise ValueError(f"不支持的数据库类型: {db_type}")