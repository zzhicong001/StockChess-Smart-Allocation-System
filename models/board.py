import datetime
import sqlite3
from models.database import get_db
from models.index_calc import calc_board_index

def get_all_boards():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, name, create_date FROM board ORDER BY create_date")
    rows = c.fetchall()
    conn.close()
    return [{'id': r['id'], 'name': r['name'], 'create_date': r['create_date']} for r in rows]

def create_board(name):
    create_date = datetime.date.today().strftime('%Y%m%d')
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO board (name, create_date) VALUES (?,?)", (name, create_date))
        conn.commit()
        board_id = c.lastrowid
        return {'id': board_id, 'name': name, 'create_date': create_date}
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def delete_board(board_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM board WHERE id=?", (board_id,))
    c.execute("DELETE FROM board_stock WHERE board_id=?", (board_id,))
    c.execute("DELETE FROM board_index WHERE board_id=?", (board_id,))
    conn.commit()
    conn.close()

def get_board_stocks(board_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('''SELECT bs.ts_code, sb.name 
                 FROM board_stock bs JOIN stock_basic sb ON bs.ts_code = sb.ts_code
                 WHERE bs.board_id=?''', (board_id,))
    rows = c.fetchall()
    conn.close()
    return [{'ts_code': r['ts_code'], 'name': r['name']} for r in rows]

def add_stock_to_board(board_id, ts_code):
    add_date = datetime.date.today().strftime('%Y%m%d')
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO board_stock (board_id, ts_code, add_date) VALUES (?,?,?)",
                  (board_id, ts_code, add_date))
        conn.commit()
        # 重新计算指数
        calc_board_index(board_id)
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def remove_stock_from_board(board_id, ts_code):
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM board_stock WHERE board_id=? AND ts_code=?", (board_id, ts_code))
    conn.commit()
    conn.close()
    calc_board_index(board_id)