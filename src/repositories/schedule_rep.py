from src.database.database import get_conn
from src.models.schedule import Schedule
import datetime


def _map(row) -> Schedule:
    # Вручную распределяем поля, так как тут используется JOIN
    # row[0] = Schedule_ID, row[1] = date_time, row[2] = Film_ID, row[3] = Cinema_ID, row[4] = admin_id
    # row[5] = film_name, row[6] = cinema_name, row[7] = Film_time, row[8] = link

    date_time = row[1]
    if isinstance(date_time, str):
        date_time = datetime.datetime.strptime(date_time, '%Y-%m-%d %H:%M:%S')

    return Schedule(
        schedule_id=row[0],
        date_time=date_time,
        film_id=row[2],
        cinema_id=row[3],
        admin_id=row[4],
        film_name=row[5],
        cinema_name=row[6],
        film_time=row[7],
        cinema_link=row[8]
    )


def create(date_time: datetime.datetime, film_id: int, cinema_id: int, admin_id: int) -> None:
    conn = get_conn()
    cur = conn.cursor()
    # Преобразуем datetime в строку для SQLite
    dt_str = date_time.strftime('%Y-%m-%d %H:%M:%S')
    cur.execute(
        "INSERT INTO Schedule (date_time, Film_ID, Cinema_ID, admin_id) VALUES (?, ?, ?, ?)",
        (dt_str, film_id, cinema_id, admin_id)
    )
    conn.commit()
    conn.close()


def get_all() -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    # Делаем JOIN, чтобы получить имена фильма и кинотеатра
    cur.execute("""
        SELECT 
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        ORDER BY s.date_time DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_cinema(cinema_id: int) -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        WHERE s.Cinema_ID = ?
        ORDER BY s.date_time ASC
    """, (cinema_id,))
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_film(film_id: int) -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        WHERE s.Film_ID = ?
        ORDER BY s.date_time ASC
    """, (film_id,))
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_id(schedule_id: int) -> Schedule | None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        WHERE s.Schedule_ID = ?
    """, (schedule_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def update(schedule_id: int, date_time: datetime.datetime, film_id: int, cinema_id: int, admin_id: int) -> None:
    conn = get_conn()
    cur = conn.cursor()
    dt_str = date_time.strftime('%Y-%m-%d %H:%M:%S')
    cur.execute(
        "UPDATE Schedule SET date_time = ?, Film_ID = ?, Cinema_ID = ?, admin_id = ? WHERE Schedule_ID = ?",
        (dt_str, film_id, cinema_id, admin_id, schedule_id)
    )
    conn.commit()
    conn.close()


def delete(schedule_id: int) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM Schedule WHERE Schedule_ID = ?", (schedule_id,))
    conn.commit()
    conn.close()


def delete_expired(now: datetime.datetime | None = None) -> int:
    """Удаляет сеансы, которые уже закончились (начало + длительность фильма < now).

    Возвращает количество удалённых сеансов.
    """
    if now is None:
        now = datetime.datetime.now()
    now_str = now.strftime('%Y-%m-%d %H:%M:%S')
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        DELETE FROM Schedule
        WHERE Schedule_ID IN (
            SELECT s.Schedule_ID
            FROM Schedule s
            JOIN Film f ON s.Film_ID = f.Film_ID
            WHERE datetime(s.date_time, '+' || COALESCE(f.Film_time, 0) || ' minutes') < ?
        )
    """, (now_str,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted


def get_all_sorted_by_date(asc: bool = True) -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    order = "ASC" if asc else "DESC"
    cur.execute(f"""
        SELECT
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        ORDER BY s.date_time {order}
    """)
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_all_sorted_by_cinema(asc: bool = True) -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    order = "ASC" if asc else "DESC"
    cur.execute(f"""
        SELECT
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        ORDER BY c.name {order}
    """)
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_all_sorted_by_film(asc: bool = True) -> list[Schedule]:
    conn = get_conn()
    cur = conn.cursor()
    order = "ASC" if asc else "DESC"
    cur.execute(f"""
        SELECT
            s.Schedule_ID, s.date_time, s.Film_ID, s.Cinema_ID, s.admin_id,
            f.film_name, c.name, f.Film_time, c.link
        FROM Schedule s
        JOIN Film f ON s.Film_ID = f.Film_ID
        JOIN Cinema c ON s.Cinema_ID = c.Cinema_ID
        ORDER BY f.film_name {order}
    """)
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]