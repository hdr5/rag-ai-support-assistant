#MODELS.PY
from typing import Annotated, Sequence, List, TypedDict
from langchain_core.messages import BaseMessage
from langchain_core.documents import Document
from langgraph.graph import add_messages

from typing import Annotated, Sequence, List, TypedDict

from langchain_core.messages import BaseMessage
from langchain_core.documents import Document
from langgraph.graph import add_messages


class State(TypedDict):

    messages: Annotated[
        Sequence[BaseMessage],
        add_messages
    ]

    language: str
    context: List[Document]

    session_id: str

    conversation_mode: str

    active_topic: str | None

    last_intent: str | None

    clarification_attempts: int
