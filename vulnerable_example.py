# Vulnerable Python source code example
import os
import sqlite3

def login(user, password):
    # Hardcoded password vulnerability
    if password == "supersecret123":
        print("Logged in!")
    else:
        print("Access denied.")

def run_eval():
    # Use of eval vulnerability
    user_input = input("Enter Python code: ")
    eval(user_input)

def sql_injection():
    # SQL Injection vulnerability
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    username = input("Username: ")
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    print(cursor.fetchall())
    conn.close()

def command_injection():
    # Command Injection vulnerability
    cmd = input("Enter command: ")
    os.system(cmd)

if __name__ == "__main__":
    login("admin", "supersecret123")
    run_eval()
    sql_injection()
    command_injection()
