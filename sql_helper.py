import hashlib
from datetime import datetime
from db_config import get_connection

def init_db():
    """如果是 SQLite，则执行 init_db.sql；远程数据库假设表已存在"""
    conn = get_connection()
    if 'sqlite3' in str(type(conn)):
        with open('init_db.sql', 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
    conn.close()

def file_hash(filepath):
    hasher = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def check_version(part_name, filepath):
    """
    返回: True - 全新零件，可下发
          False - 存在同名但哈希不同，版本冲突
          None - 完全相同，跳过
    """
    conn = get_connection()
    cursor = conn.cursor()
    # 使用参数化查询防止注入
    cursor.execute("SELECT file_hash FROM drawings WHERE part_name=? ORDER BY id DESC LIMIT 1", (part_name,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return True
    if row[0] != file_hash(filepath):
        return False
    return None

def register_release(part_name, filepath):
    conn = get_connection()
    cursor = conn.cursor()
    fhash = file_hash(filepath)
    cursor.execute(
        "INSERT INTO drawings (part_name, file_path, file_hash, release_time) VALUES (?, ?, ?, ?)",
        (part_name, filepath, fhash, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()