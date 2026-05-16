from repositories.user_repository import get_user_by_username


def login_user(username: str, password: str):
    """
    Sprawdza login i hasło użytkownika.
    Jeśli dane są poprawne, zwraca dane użytkownika.
    Jeśli nie, zwraca None.
    """

    user = get_user_by_username(username)

    if user is None:
        return None

    if user["password"] != password:
        return None

    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"],
    }


def logout_user():
    """
    Czyści dane zalogowanego użytkownika z sesji Streamlit.
    """
    return None