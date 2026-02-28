import mysql.connector
from mysql.connector import Error
import matplotlib.pyplot as plt

# Define the target emotion
TARGET_EMOTION = "sadness"
TARGET_EMOTION_ID = 2  # Assuming "sadness" has an ID of 2 in the Emotions table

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

# Fetch Data for a Specific Emotion
def fetch_emotion_data(connection, emotion_id):
    try:
        cursor = connection.cursor()
        query = """
        SELECT S.session_id, SE.emotion_score
        FROM Sessions S
        JOIN Session_Emotions SE ON S.session_id = SE.session_id
        WHERE SE.emotion_id = %s
        ORDER BY S.session_id
        """
        cursor.execute(query, (emotion_id,))
        results = cursor.fetchall()
        session_ids = [row[0] for row in results]
        emotion_scores = [row[1] for row in results]
        return session_ids, emotion_scores
    except Error as e:
        print(f"Error fetching emotion data: {e}")
        return [], []

# Insert into Sessions Table
def insert_session(connection, event_id):
    try:
        cursor = connection.cursor()
        # Find the next session number for the event
        query = "SELECT COALESCE(MAX(session_number), 0) + 1 FROM Sessions WHERE event_id = %s"
        cursor.execute(query, (event_id,))
        session_number = cursor.fetchone()[0]

        # Insert the new session
        query = "INSERT INTO Sessions (event_id, session_number) VALUES (%s, %s)"
        cursor.execute(query, (event_id, session_number))
        connection.commit()
        print(f"Session {session_number} created for Event ID {event_id}.")
        return cursor.lastrowid  # Return session_id
    except Error as e:
        print(f"Error inserting session: {e}")
        return None

# Insert Emotion Scores into Session_Emotions Table
def insert_session_emotions(connection, session_id, emotion_scores):
    try:
        cursor = connection.cursor()
        for emotion_id, emotion_score in emotion_scores.items():
            query = """
            INSERT INTO Session_Emotions (session_id, emotion_id, emotion_score)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (session_id, emotion_id, emotion_score))
        connection.commit()
        print(f"Emotions inserted for Session ID {session_id}.")
    except Error as e:
        print(f"Error inserting session emotions: {e}")

# Plot Emotion Trend
def plot_emotion_trend(session_ids, emotion_scores, target_emotion):
    if not session_ids:
        print(f"No data found for {target_emotion}.")
        return

    plt.figure(figsize=(10, 6))
    plt.plot(session_ids, emotion_scores, marker="o", color="blue", linestyle="-", label=target_emotion)
    plt.title(f"Emotion Trend: {target_emotion.capitalize()}", fontsize=16)
    plt.xlabel("Session ID", fontsize=14)
    plt.ylabel("Emotion Score", fontsize=14)
    plt.xticks(session_ids)  # Explicitly setting session IDs as x-axis ticks
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.legend()
    plt.show()

# Main Function
def main():
    # Connect to the database
    connection = create_connection()
    if not connection:
        return

    # User Input: Event ID
    event_id = input("Enter the Event ID for which you want to create a session: ")
    if not event_id.isdigit():
        print("Invalid Event ID. Please enter a numeric value.")
        return
    event_id = int(event_id)

    # Create a new session
    session_id = insert_session(connection, event_id)
    if not session_id:
        return

    # User Input: Emotion Scores
    print("Enter emotion scores as comma-separated values (emotion_id:score). Example: 1:0.8,2:0.5")
    try:
        emotion_scores_input = input("Enter emotion scores: ")
        emotion_scores = {
            int(k): float(v) for k, v in 
            (item.split(":") for item in emotion_scores_input.split(","))
        }
        insert_session_emotions(connection, session_id, emotion_scores)
    except Exception as e:
        print(f"Error processing emotion scores: {e}")
        return

    # Fetch and plot emotion trend for sadness
    session_ids, emotion_scores = fetch_emotion_data(connection, TARGET_EMOTION_ID)
    plot_emotion_trend(session_ids, emotion_scores, TARGET_EMOTION)

    # Close the connection
    connection.close()

if __name__ == "__main__":
    main()
