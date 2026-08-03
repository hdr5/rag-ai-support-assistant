
from config import LLM


def generate_clarification(query, reason=None):

    prompt = f"""
The user's message is unclear.

User message:
"{query}"

Ask ONE short clarification question.

Rules:
- Ask only one question.
- Do not assume missing information.
- Do not answer the user.
- Return only the question.

"""

    response = LLM.invoke(prompt)

    return response.content.strip()

