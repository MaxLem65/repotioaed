from flask import Flask, request, Response
from botbuilder.core import BotFrameworkAdapter, BotFrameworkAdapterSettings, TurnContext
from botbuilder.schema import Activity
import asyncio
import os
import requests
import time

# ✅ Identifiants Azure Bot Service
app_id = os.environ.get("MicrosoftAppId", "df5e8efa-6488-4f9b-ba4f-7be4e0737661")
app_password = os.environ.get("MicrosoftAppPassword", "gth8Q~ZtCeCBpcNLcEkKdisF~8XN.0vlOV.NldsO")

adapter_settings = BotFrameworkAdapterSettings(app_id, app_password)
adapter = BotFrameworkAdapter(adapter_settings)

app = Flask(__name__)
loop = asyncio.get_event_loop()

@app.route("/api/messages", methods=["POST"])
def messages():
    if "application/json" in request.headers.get("Content-Type", ""):
        body = request.json
    else:
        return Response(status=415)

    activity = Activity().deserialize(body)

    async def call_bot_logic(turn_context: TurnContext):
        user_input = turn_context.activity.text

        # Appel à Azure AI Foundry
        response = call_foundry(user_input)

        await turn_context.send_activity(response)

    task = loop.create_task(adapter.process_activity(activity, request.headers.get("Authorization", ""), call_bot_logic))
    loop.run_until_complete(task)
    return Response(status=200)

def call_foundry(user_input):
    project_base_url = "https://aiprojects25mlem.services.ai.azure.com/api/projects/ai_projects"
    headers = {
        "api-key": "Dgt9GfaYoxxH4SWzJwqJfZMnNHX95UBN7S2XWHsWUcS9KVnjS3TrJQQJ99BHACYeBjFXJ3w3AAAAACOGmvc2",
        "Content-Type": "application/json"
    }

    # Créer un thread
    create_thread_url = f"{project_base_url}/threads"
    thread_res = requests.post(create_thread_url, headers=headers)
    thread_id = thread_res.json()["id"]

    # Ajouter message
    requests.post(
        f"{create_thread_url}/{thread_id}/messages",
        headers=headers,
        json={"role": "user", "content": user_input}
    )

    # Lancer le run
    assistant_id = "asst_6q9AcpEhop3PS5AHSH0j8Na1"
    run_url = f"{create_thread_url}/{thread_id}/runs"
    run_res = requests.post(run_url, headers=headers, json={"assistant_id": assistant_id})
    run_id = run_res.json()["id"]

    # Pause basique (ou à remplacer par polling + statut)
    time.sleep(3)

    # Lire la réponse
    messages_url = f"{create_thread_url}/{thread_id}/messages"
    messages_res = requests.get(messages_url, headers=headers)
    messages = messages_res.json()["data"]

    for msg in reversed(messages):
        if msg["role"] == "assistant":
            return msg["content"]

    return "Désolé, je n’ai pas pu générer de réponse."

if __name__ == "__main__":
    app.run(port=3978)
