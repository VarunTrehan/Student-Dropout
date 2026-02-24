from typing import List


def suggest_interventions(risk_level: str) -> List[str]:
    """
    Simple rule-based intervention engine anchored on predicted risk level.
    """
    risk_level = risk_level.upper()

    if risk_level == "HIGH":
        return [
            "Schedule immediate counseling session with student.",
            "Arrange extra academic support or remedial classes.",
            "Notify parents/guardians about academic risk.",
            "Create a personalized study and attendance improvement plan.",
        ]
    if risk_level == "MEDIUM":
        return [
            "Monitor attendance and assignment submission closely.",
            "Encourage participation in class and group activities.",
            "Offer optional tutoring or study group sessions.",
        ]
    # LOW
    return [
        "Continue regular academic support.",
        "Recognize consistent performance to reinforce engagement.",
    ]

