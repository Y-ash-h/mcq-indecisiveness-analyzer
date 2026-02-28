import mysql.connector
from mysql.connector import Error

# Define your emotions list
EMOTION_TYPES = [
    "empty", "sadness", "enthusiasm", "neutral", "worry",
    "surprise", "love", "fun", "hate", "happiness", 
    "boredom", "relief", "anger"
]

# Establish Database Connection
def create_connection():
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",  # Replace with your host
            user="root",  # Replace with your MySQL username
            password="siddhant",  # Replace with your MySQL password
            database="interactive_story"  # Replace with your database name
        )
        if connection.is_connected():
            print("Connection established successfully!")
            return connection
    except Error as e:
        print(f"Error: {e}")
        return None

# Insert into Events Table
def insert_event(connection, event_description):
    try:
        cursor = connection.cursor()
        query = "INSERT INTO events (event_description) VALUES (%s)"
        cursor.execute(query, (event_description,))
        connection.commit()
        print(f"Event inserted successfully!")
        return cursor.lastrowid  # Return event_id
    except Error as e:
        print(f"Error inserting event: {e}")
        return None

# Insert into Sessions Table
def insert_session(connection, event_id, session_description):
    try:
        cursor = connection.cursor()

        # Find the next session number for the event
        query = "SELECT COALESCE(MAX(session_number), 0) + 1 FROM sessions WHERE event_id = %s"
        cursor.execute(query, (event_id,))
        session_number = cursor.fetchone()[0]

        # Insert the new session
        query = "INSERT INTO sessions (event_id, session_number, session_description) VALUES (%s, %s, %s)"
        cursor.execute(query, (event_id, session_number, session_description))
        connection.commit()
        print(f"Session {session_number} created for Event ID {event_id}.")
        return cursor.lastrowid  # Return session_id
    except Error as e:
        print(f"Error inserting session: {e}")
        return None

# Insert into Input Table
def insert_input(connection, session_id, event_id, user_input):
    try:
        cursor = connection.cursor()
        query = "INSERT INTO input (session_id, event_id, input) VALUES (%s, %s, %s)"
        cursor.execute(query, (session_id, event_id, user_input))
        connection.commit()
        print(f"Input inserted successfully for Session ID {session_id}.")
    except Error as e:
        print(f"Error inserting input: {e}")

# Insert into Questions Table
def insert_questions(connection, session_id, question_emotions):
    try:
        cursor = connection.cursor()
        for emotion_id, intensity in question_emotions.items():
            query = """
            INSERT INTO questions (session_id, emotion_id, emotion_intensity)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (session_id, emotion_id, intensity))
        connection.commit()
        print(f"Questions inserted for Session ID {session_id}.")
    except mysql.connector.Error as e:
        print(f"Error inserting session questions: {e}")

# Main Function
def main():
    # Connect to the database
    connection = create_connection()
    if not connection:
        return

    # Insert event (comment this out or dynamically provide input during runtime)
    # Example: Replace with dynamic input as needed
    # event_id = insert_event(connection, "Event description here")
    # if not event_id:
    #     return

    # Insert session (example without hardcoding)
    # Example: Replace with dynamic input
    # session_id = insert_session(connection, event_id, "Session description here")
    # if not session_id:
    #     return

    # Insert user input into input table
    # Example: Replace with dynamic input
    # insert_input(connection, session_id, event_id, "User paragraph here")

    # Insert questions dynamically
    # Example:
    # question_emotions = {1: 2, 2: 3, 3: 1}  # Emotion ID -> Intensity
    # insert_questions(connection, session_id, question_emotions)

    # Close the connection
    connection.close()

if __name__ == "__main__":
    main()
