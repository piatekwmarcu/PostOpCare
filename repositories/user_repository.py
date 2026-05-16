from database.db import get_connection


def get_user_by_username(username: str):
    """
    Pobiera użytkownika z bazy danych po loginie.
    Jeśli użytkownik nie istnieje, zwraca None.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, username, password, role
        FROM users
        WHERE username = ?
    """, (username,))

    user = cursor.fetchone()
    connection.close()

    return user