questions = {
    "start": {
        "question": "What is your skin type?",
        "options": ["Oily", "Dry", "Combination", "Sensitive"],
        "next": "concern",
    },
    "concern": {
        "question": "Do you have acne?",
        "options": ["Yes", "No", "Sometimes"],
        "next": "stress",
    },
    "stress": {
        "question": "Have you been stressed lately?",
        "options": ["Yes", "No", "Sometimes", "Other"],
        "next": None,
    },
}


def get_next_question(user_response: dict) -> dict:
    current = user_response.get("current")
    answer = user_response.get("answer")

    _ = answer

    if current == "start":
        return questions["concern"]
    if current == "concern":
        return questions["stress"]
    return {"message": "End of questions"}