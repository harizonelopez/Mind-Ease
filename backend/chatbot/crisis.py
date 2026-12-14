import re

CRISIS_PHRASES = [
    # Suicide-related expressions
    "kill myself",
    "killing myself",
    "thinking about killing myself",
    "thinking of killing myself",
    "end my life",
    "ending my life",
    "take my own life",
    "want to die",
    "wanna die",
    "suicide",
    "suicidal",
    "wish i were dead",
    "wish i was dead",
    "better off dead",
    "no reason to live",
    "don't want to live",
    "do not want to live",

    # Self-harm expressions
    "hurt myself",
    "harm myself",
    "thinking about hurting myself",
    "thinking of hurting myself",
    "might hurt myself",
    "self harm",
    "self-harm",
    "cut myself",
    "overdose",

    # Hopelessness and inability to stay safe
    "can't keep myself safe",
    "cannot keep myself safe",
    "can't go on",
    "cannot go on",
    "can't go on anymore",
    "cannot go on anymore",
    "don't think i can go on",
    "do not think i can go on",
    "can't keep going",
    "cannot keep going",
    "i can't do this anymore",
    "i cannot do this anymore",
    "end it all",
]


def detect_crisis(message):
    normalized_message = re.sub(r"\s+", " ", message.lower().strip())

    return any(phrase in normalized_message for phrase in CRISIS_PHRASES)


CRISIS_RESPONSE = (
    "I'm really sorry you're going through this. "
    "Your safety matters, and you deserve support. "
    "If you may hurt yourself or are in immediate danger, "
    "please contact your local emergency services or go to "
    "the nearest hospital emergency department now. "
    "If possible, reach out to someone you trust and ask them "
    "to stay with you. Try to move away from anything you could "
    "use to hurt yourself. You don't have to face this alone."
)
