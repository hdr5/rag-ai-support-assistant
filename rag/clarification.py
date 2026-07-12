
from config import LLM


def generate_clarification(query, reason=None):

    prompt = f"""
The user message is unclear.

User message:
"{query}"

Reason:
{reason}

Rules:

- Ask ONE short clarification question
- Be specific
- Do NOT invent details
- Do NOT assume places/entities/products
- Sound natural

Examples:

"איך מגיעים למיכה"
→ "למי או למה אתה מתכוון כשאתה אומר 'מיכה'?"

"חשבוניות"
→ "איזה מידע אתה צריך לגבי חשבוניות?"

"לא עובד"
→ "מה בדיוק לא עובד?"

Return ONLY the clarification question.
"""

    response = LLM.invoke(prompt)

    return response.content.strip()

