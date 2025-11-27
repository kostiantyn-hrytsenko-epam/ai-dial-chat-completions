import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


class CustomDialClient(BaseClient):
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, conversation: Conversation) -> Message:
        #TODO:
        # Take a look at README.md of how the request and regular response are looks like!
        # 1. Create headers dict with api-key and Content-Type
        # 2. Create request_data dictionary with:
        #   - "messages": convert messages list to dict format using msg.to_dict() for each message
        # 3. Make POST request using requests.post() with:
        #   - URL: self._endpoint
        #   - headers: headers from step 1
        #   - json: request_data from step 2
        # 4. Get content from response, print it and return message with assistant role and content
        # 5. If status code != 200 then raise Exception with format: f"HTTP {response.status_code}: {response.text}"
        headers = {
            "Api-Key": self._api_key,
            "Content-Type": "application/json"
        }

        content = {
            "messages": conversation.get_messages_as_dict()
        }

        response = requests.post(self._endpoint, json=content, headers=headers)

        if response.status_code == 200:
            completion = response.json()
            if choices := completion.get("choices"):
                if message := choices[0].get("message"):
                    content = message.get("content")
                    print(content, end='')
                    return Message(Role.AI, content)
        else:
            print(response.text, end='')
            return Message(Role.AI, "".join(response.text))

        raise Exception("No choices in response found")

    async def stream_completion(self, conversation: Conversation) -> Message:
        #TODO:
        # Take a look at README.md of how the request and streamed response chunks are looks like!
        # 1. Create headers dict with api-key and Content-Type
        # 2. Create request_data dictionary with:
        #    - "stream": True  (enable streaming)
        #    - "messages": convert messages list to dict format using msg.to_dict() for each message
        # 3. Create empty list called 'contents' to store content snippets
        # 4. Create aiohttp.ClientSession() using 'async with' context manager
        # 5. Inside session, make POST request using session.post() with:
        #    - URL: self._endpoint
        #    - json: request_data from step 2
        #    - headers: headers from step 1
        #    - Use 'async with' context manager for response
        # 6. Get content from chunks (don't forget that chunk start with `data: `, final chunk is `data: [DONE]`), print
        #    chunks, collect them and return as assistant message
        headers = {
            "Api-Key": self._api_key,
            "Content-Type": "application/json"
        }

        content = {
            "stream": True,
            "messages": conversation.get_messages_as_dict()
        }

        contents = []
        async with (aiohttp.ClientSession() as session):
            async with session.post(self._endpoint, json=content, headers=headers) as response:
                if response.status == 200:
                    async for line in response.content:
                        line_string = line.decode("utf-8")
                        if line_string.startswith("data:"):
                            chunk_data = line_string[6:].strip()
                            if chunk_data != "[DONE]":
                                content_chunk = self._get_chunk_content(chunk_data)
                                print(content_chunk, end='')
                                contents.append(content_chunk)
                            else:
                                print()
                else:
                    print(await response.text, end='')

        return Message(role=Role.AI, content="\n".join(contents))

    def _get_chunk_content(self, chunk) -> str:
        json_chunk = json.loads(chunk)
        if choices := json_chunk.get("choices"):
            delta = choices[0].get("delta", {})
            return delta.get("content", '')
        return ""



