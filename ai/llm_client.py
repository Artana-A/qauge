
import os

from dotenv import load_dotenv
from ollama import Client, ResponseError


load_dotenv()


class QuantLensLLMClient:
    """Client for communicating with the local Ollama API."""

    def __init__(self):

        self.host = os.getenv(
            "OLLAMA_HOST",
            "http://localhost:11434"
        )

        self.model = os.getenv(
            "OLLAMA_MODEL",
            "qwen3.5:9b-q4_K_M"
        )

        self.client = Client(
            host=self.host,
            timeout=180.0
        )

    def chat(
        self,
        messages: list,
        tools: list | None = None
    ):

        options = {
            "temperature": 0.1,
            "num_ctx": 4096
        }

        parameters = {
            "model": self.model,
            "messages": messages,
            "options": options,
            "think": False
        }

        if tools:
            parameters["tools"] = tools

        try:
            return self.client.chat(**parameters)
        except ResponseError as error:
            if "CUDA error: shared object initialization failed" not in str(error):
                raise
            # Retry this request on CPU without changing the local Ollama service.
            parameters["options"] = {**options, "num_gpu": 0}
            return self.client.chat(**parameters)


def main():

    llm = QuantLensLLMClient()

    print("\nQuantLens LLM Connection Test\n")

    print(f"Model: {llm.model}")
    print(f"Host: {llm.host}")
    print("Thinking Mode: OFF")

    response = llm.chat([
        {
            "role": "system",
            "content": (
                "You are QuantLens, "
                "a financial research assistant "
                "for Indonesian stocks."
            )
        },
        {
            "role": "user",
            "content": (
                "Perkenalkan dirimu dalam "
                "dua kalimat bahasa Indonesia."
            )
        }
    ])

    print("\nAI Response:\n")
    print(response.message.content)


if __name__ == "__main__":
    main()
