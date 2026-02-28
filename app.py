# import os
# import requests
# import torch
# import torch.nn.functional as F
# from flask import Flask, render_template, request, jsonify
# from transformers import AutoTokenizer, AutoModel
# from dotenv import load_dotenv
# from groq import Groq
# from emotional import EmotionDetector
# load_dotenv()

# app = Flask(__name__)

# # Load the sentence-transformer model and tokenizer
# tokenizer = AutoTokenizer.from_pretrained('sentence-transformers/all-mpnet-base-v2')
# model = AutoModel.from_pretrained('sentence-transformers/all-mpnet-base-v2')


# def mean_pooling(model_output, attention_mask):
#     """Mean Pooling - Takes attention mask into account for correct averaging."""
#     token_embeddings = model_output[0]
#     input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
#     return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


# def compute_similarity(event, thoughts):
#     """Compute cosine similarity between event and thoughts embeddings."""
#     sentences = [event, thoughts]
#     encoded_input = tokenizer(sentences, padding=True, truncation=True, return_tensors='pt')
#     with torch.no_grad():
#         model_output = model(**encoded_input)
#     sentence_embeddings = mean_pooling(model_output, encoded_input['attention_mask'])
#     sentence_embeddings = F.normalize(sentence_embeddings, p=2, dim=1)
#     similarity = torch.cosine_similarity(sentence_embeddings[0], sentence_embeddings[1], dim=0).item()
#     return similarity


# @app.route('/')
# def index():
#     return render_template('index.html')


# def generate_fallback_questions(event, thoughts, emotions):
#     questions = [
#         f"Q1: Given the event '{event}', what would be the most appropriate reaction?\n"
#         "A) Remain calm and assess the situation\n"
#         "B) Seek immediate help from others\n"
#         "C) Take decisive action based on instinct",

#         f"Q2: Considering the thoughts '{thoughts}', how should one process these emotions?\n"
#         "A) Reflect on them privately\n"
#         "B) Discuss them with a trusted friend\n"
#         "C) Channel them into a productive activity",

#         f"Q3: With the emotions being {', '.join(emotions)}, what's the best way to manage them?\n"
#         "A) Practice mindfulness techniques\n"
#         "B) Express them openly\n"
#         "C) Distract oneself with unrelated activities"
#     ]
#     return questions


# @app.route('/generate_questions', methods=['POST'])
# def generate_questions():
#     data = request.json
#     event = data['event']
#     thoughts = data['thoughts']
#     emotions = []

#     # Determine emotions based on user input
#     if 'happy' in thoughts.lower() or 'joy' in thoughts.lower():
#         emotions.append('joy')
#     if 'sad' in thoughts.lower() or 'upset' in thoughts.lower():
#         emotions.append('sadness')
#     if 'angry' in thoughts.lower() or 'mad' in thoughts.lower():
#         emotions.append('anger')

#     # Calculate similarity (relevance check)
#     similarity = compute_similarity(event, thoughts)
#     print(similarity)
#     if similarity < 0.2:
#         return jsonify(message="Your input is not relevant enough to the event for generating meaningful questions.")

#     prompt = f"""Given the following event and associated thoughts and emotions, generate 3 multiple-choice questions about how a character should react in this situation. Each question should have 3 options.

# Event: {event}
# Thoughts: {thoughts}
# Emotions: {', '.join(emotions)}

# Format the questions as follows:
# Q1: [Question]
# A) [Option A]
# B) [Option B]
# C) [Option C]

# Q2: [Question]
# A) [Option A]
# B) [Option B]
# C) [Option C]

# Q3: [Question]
# A) [Option A]
# B) [Option B]
# C) [Option C]

# DO NOT WRITE ANYTHING EXCEPT THE GIVEN THREE QUESTIONS ALONG WITH THEIR OPTIONS."""

#     try:
#         print("Sending request to Groq API with the following prompt:")
#         print(prompt)  # Print the prompt for debugging

#         client = Groq(api_key=os.getenv('GROQ_API_KEY'))
#         chat_completion = client.chat.completions.create(
#             messages=[
#                 {"role": "system", "content": "Your job is to follow user instruction from the given text."},
#                 {"role": "user", "content": prompt}
#             ],
#             model="llama-3.1-8b-instant",
#             stream=False,
#         )

#         response_content = chat_completion.choices[0].message.content.strip()
#         print(f"Groq API Response: {response_content}")  # Debug print

#         # Parse the questions into a structured format
#         questions = []
#         question_blocks = response_content.split('\n\n')

#         for block in question_blocks:
#             lines = block.split('\n')
#             if len(lines) < 4:
#                 print(f"Skipping malformed block: {block}")  # Debugging malformed blocks
#                 continue  # Skip malformed responses

#             question = lines[0].strip().replace('Q:', '').strip()
#             options = {
#                 "A": lines[1].split('A) ')[1] if 'A) ' in lines[1] else "",
#                 "B": lines[2].split('B) ')[1] if 'B) ' in lines[2] else "",
#                 "C": lines[3].split('C) ')[1] if 'C) ' in lines[3] else ""
#             }

#             questions.append({
#                 "question": question,
#                 "options": options
#             })

#     except Exception as e:
#         print(f"An error occurred: {str(e)}")  # Detailed error message
#         return jsonify(error=str(e))

#     return jsonify(questions=questions)



# @app.route('/detect_emotions', methods=['POST'])
# def analyze_emotions():
#     try:
#         data = request.get_json()
#         print("Received data:", data)  # Debugging line

#         if not data or 'event' not in data or 'thoughts' not in data:
#             return jsonify({
#                 'error': 'Both event and thoughts must be provided'
#             }), 400

#         event = data['event']
#         thoughts = data['thoughts']
        
#         result = EmotionDetector.analyze(event, thoughts)
#         print("Emotion analysis result:", result)  # Debugging line
#         return jsonify(result)

#     except Exception as e:
#         app.logger.error(f"Error in emotion detection: {str(e)}")
#         return jsonify({
#             'error': 'Internal server error during emotion detection',
#             'details': str(e)
#         }), 500


# @app.route('/submit_decision', methods=['POST'])
# def submit_decision():
#     data = request.json
#     changes = data['changes']
#     indecisive = data.get('indecisive', False)  # Check for indecisive flag in the request

#     if indecisive:
#         message = "You seemed indecisive during this decision-making process. Take a moment to reflect."
#     else:
#         message = "Your decision has been recorded successfully."

#     return jsonify(message=message, indecisive=indecisive)


# if __name__ == '__main__':
#     app.run(debug=True)



import os
import requests
import torch
import torch.nn.functional as F
from flask import Flask, render_template, request, jsonify
from transformers import AutoTokenizer, AutoModel
from dotenv import load_dotenv
from groq import Groq
from emotional import EmotionDetector

load_dotenv()

app = Flask(__name__)

# Load the sentence-transformer model and tokenizer
tokenizer = AutoTokenizer.from_pretrained('sentence-transformers/all-mpnet-base-v2')
model = AutoModel.from_pretrained('sentence-transformers/all-mpnet-base-v2')


def mean_pooling(model_output, attention_mask):
    """Mean Pooling - Takes attention mask into account for correct averaging."""
    token_embeddings = model_output[0]
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


def compute_similarity(event, thoughts):
    """Compute cosine similarity between event and thoughts embeddings."""
    sentences = [event, thoughts]
    encoded_input = tokenizer(sentences, padding=True, truncation=True, return_tensors='pt')
    with torch.no_grad():
        model_output = model(**encoded_input)
    sentence_embeddings = mean_pooling(model_output, encoded_input['attention_mask'])
    sentence_embeddings = F.normalize(sentence_embeddings, p=2, dim=1)
    similarity = torch.cosine_similarity(sentence_embeddings[0], sentence_embeddings[1], dim=0).item()
    return similarity


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate_questions', methods=['POST'])
def generate_questions():
    data = request.json
    event = data['event']
    thoughts = data['thoughts']
    emotions = data.get('emotions', [])

    if len(emotions) < 3:
        return jsonify(error="Not enough emotional data provided to generate questions.")

    # Calculate similarity (relevance check)
    similarity = compute_similarity(event, thoughts)
    if similarity < 0.2:
        return jsonify(message="Your input is not relevant enough to the event for generating meaningful questions.")

    prompt = f"""Given the following event, associated thoughts, and top 3 emotions, generate 3 multiple-choice questions. Each question should target one emotion, and its options (A, B, C) should vary in the intensity of that emotion (low, medium, high).

Event: {event}
Thoughts: {thoughts}
Emotions: {emotions}

Format the questions as follows:
Q1: [Question for Emotion 1]
A) [Option A with low intensity]
B) [Option B with medium intensity]
C) [Option C with high intensity]

Q2: [Question for Emotion 2]
A) [Option A with low intensity]
B) [Option B with medium intensity]
C) [Option C with high intensity]

Q3: [Question for Emotion 3]
A) [Option A with low intensity]
B) [Option B with medium intensity]
C) [Option C with high intensity]"""

    try:
        client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "Your job is to follow user instruction from the given text."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.1-8b-instant",
            stream=False,
        )

        response_content = chat_completion.choices[0].message.content.strip()
        questions = []
        question_blocks = response_content.split('\n\n')

        for block in question_blocks:
            lines = block.split('\n')
            if len(lines) < 4:
                continue

            question = lines[0].strip().replace('Q:', '').strip()
            options = {
                "A": lines[1].split('A) ')[1] if 'A) ' in lines[1] else "",
                "B": lines[2].split('B) ')[1] if 'B) ' in lines[2] else "",
                "C": lines[3].split('C) ')[1] if 'C) ' in lines[3] else ""
            }

            questions.append({
                "question": question,
                "options": options
            })

    except Exception as e:
        return jsonify(error=str(e))

    return jsonify(questions=questions)


@app.route('/detect_emotions', methods=['POST'])
def analyze_emotions():
    try:
        data = request.get_json()
        if not data or 'event' not in data or 'thoughts' not in data:
            return jsonify({'error': 'Both event and thoughts must be provided'}), 400

        event = data['event']
        thoughts = data['thoughts']
        result = EmotionDetector.analyze(event, thoughts)
        return jsonify(result)

    except Exception as e:
        app.logger.error(f"Error in emotion detection: {str(e)}")
        return jsonify({'error': 'Internal server error during emotion detection', 'details': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
