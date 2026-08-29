from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection


def authenticate_user(username, password):
	connection = get_connection()
	cursor = connection.cursor(dictionary=True)
	try:
		cursor.execute(
			"SELECT id, username, role, password FROM users WHERE username = %s",
			(username,),
		)
		user = cursor.fetchone()
		if not user:
			return None
		stored_password = user.pop("password")
		valid = check_password_hash(stored_password, password)
		if not valid:
			valid = stored_password == password
		return user if valid else None
	finally:
		cursor.close()
		connection.close()


def register_user(username, password):
	connection = get_connection()
	cursor = connection.cursor(dictionary=True)
	try:
		cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
		if cursor.fetchone():
			raise ValueError("Username is already registered.")
		cursor.execute(
			"INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
			(username, generate_password_hash(password), "user"),
		)
		connection.commit()
		return {"id": cursor.lastrowid, "username": username, "role": "user"}
	finally:
		cursor.close()
		connection.close()
