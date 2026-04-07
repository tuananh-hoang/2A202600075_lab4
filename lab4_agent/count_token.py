import tiktoken
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage

def count_tokens(messages: list, model: str = "gpt-4o-mini") -> int:
    """Đếm chính xác số token sẽ được gửi cho OpenAI"""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("o200k_base")  # fallback cho gpt-4o series

    if model in {"gpt-4o-mini", "gpt-4o", "gpt-4o-2024-08-06"}:
        tokens_per_message = 3
        tokens_per_name = 1
    else:
        tokens_per_message = 4
        tokens_per_name = 1

    num_tokens = 0

    for message in messages:
        num_tokens += tokens_per_message  # overhead cho mỗi message

        if isinstance(message, BaseMessage):
            content = message.content
            if hasattr(message, "name") and message.name:
                num_tokens += tokens_per_name
        else:
            # Trường hợp tuple ("human", "text") hoặc ("ai", "text")
            content = message[1] if isinstance(message, tuple) else str(message)

        # Đếm token của nội dung
        num_tokens += len(encoding.encode(str(content)))

        # Nếu là AIMessage có tool_calls → đếm thêm
        if isinstance(message, AIMessage) and message.tool_calls:
            for tool_call in message.tool_calls:
                num_tokens += len(encoding.encode(str(tool_call)))

    # Thêm 3 token cho "assistant" reply (luôn có ở cuối)
    num_tokens += 3

    return num_tokens