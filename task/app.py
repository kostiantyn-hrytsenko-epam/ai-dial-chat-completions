import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    #TODO:
    # 1.1. Create DialClient
    # (you can get available deployment_name via https://ai-proxy.lab.epam.com/openai/models
    #  you can import Postman collection to make a request, file in the project root `dial-basics.postman_collection.json`
    #  don't forget to add your API_KEY)
    dial_client = CustomDialClient(deployment_name="gpt-4o")
    # 1.2. Create CustomDialClient
    # 2. Create Conversation object
    conversation = Conversation()
    # 3. Get System prompt from console or use default -> constants.DEFAULT_SYSTEM_PROMPT and add to conversation
    #    messages.
    print("Enter system prompt or hit enter to use default system prompt.")
    system_prompt = input(" -> ")
    conversation.add_message(Message(Role.SYSTEM, system_prompt if system_prompt else DEFAULT_SYSTEM_PROMPT))

    # 4. Use infinite cycle (while True) and get yser message from console
    print("Enter your prompt or exit to exit")
    while True:
        user_input = input(" -> ")
        print()

        # 5. If user message is `exit` then stop the loop
        if user_input == "exit":
            break

    # 6. Add user message to conversation history (role 'user')
        conversation.add_message(Message(Role.USER, user_input))
    # 7. If `stream` param is true -> call DialClient#stream_completion()
    #    else -> call DialClient#get_completion()
        if stream:
            message = await dial_client.stream_completion(conversation)
        else:
            message = dial_client.get_completion(conversation)
        conversation.add_message(message)

        print()
    # 8. Add generated message to history
    # 9. Test it with DialClient and CustomDialClient
    # 10. In CustomDialClient add print of whole request and response to see what you send and what you get in response
    # raise NotImplementedError


asyncio.run(
    start(True)
)
