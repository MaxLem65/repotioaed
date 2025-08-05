def call_foundry(user_input):
    try:
        print("[Foundry] ▶ Démarrage de la fonction avec l'entrée utilisateur :", user_input)

        project_base_url = "https://aiprojects25mlem.services.ai.azure.com/api/projects/ai_projects"
        headers = {
            "api-key": "Dgt9GfaYoxxH4SWzJwqJfZMnNHX95UBN7S2XWHsWUcS9KVnjS3TrJQQJ99BHACYeBjFXJ3w3AAAAACOGmvc2",
            "Content-Type": "application/json"
        }

        # ➤ Étape 1 : Création du thread
        create_thread_url = f"{project_base_url}/threads"
        print("[Foundry] ⏳ Création du thread...")
        thread_res = requests.post(create_thread_url, headers=headers)

        print("[Foundry] 📥 Réponse thread:", thread_res.status_code, thread_res.text)
        if thread_res.status_code != 200:
            return f"Erreur création thread (code {thread_res.status_code}): {thread_res.text}"

        thread_json = thread_res.json()
        if "id" not in thread_json:
            return f"Réponse inattendue (pas d'ID thread) : {thread_json}"

        thread_id = thread_json["id"]
        print("[Foundry] ✅ Thread créé :", thread_id)

        # ➤ Étape 2 : Ajout du message utilisateur
        print("[Foundry] ✉ Ajout du message utilisateur dans le thread...")
        message_res = requests.post(
            f"{create_thread_url}/{thread_id}/messages",
            headers=headers,
            json={"role": "user", "content": user_input}
        )
        print("[Foundry] 📥 Réponse message:", message_res.status_code, message_res.text)
        if message_res.status_code != 200:
            return f"Erreur ajout message (code {message_res.status_code}): {message_res.text}"

        # ➤ Étape 3 : Lancement du run
        assistant_id = "asst_6q9AcpEhop3PS5AHSH0j8Na1"
        run_url = f"{create_thread_url}/{thread_id}/runs"
        print("[Foundry] 🚀 Lancement du run avec assistant_id :", assistant_id)
        run_res = requests.post(run_url, headers=headers, json={"assistant_id": assistant_id})

        print("[Foundry] 📥 Réponse run:", run_res.status_code, run_res.text)
        if run_res.status_code != 200:
            return f"Erreur lancement run (code {run_res.status_code}): {run_res.text}"

        run_json = run_res.json()
        if "id" not in run_json:
            return f"Réponse inattendue (pas d'ID run) : {run_json}"

        run_id = run_json["id"]
        print("[Foundry] ✅ Run lancé :", run_id)

        # ➤ Étape 4 : Attente simplifiée (à améliorer avec polling)
        print("[Foundry] ⏳ Pause pour laisser le run se terminer...")
        time.sleep(3)

        # ➤ Étape 5 : Lecture de la réponse
        print("[Foundry] 🔎 Lecture des messages générés...")
        messages_url = f"{create_thread_url}/{thread_id}/messages"
        messages_res = requests.get(messages_url, headers=headers)
        print("[Foundry] 📥 Réponse messages:", messages_res.status_code, messages_res.text)
        if messages_res.status_code != 200:
            return f"Erreur lecture messages (code {messages_res.status_code}): {messages_res.text}"

        messages = messages_res.json().get("data", [])
        for msg in reversed(messages):
            if msg.get("role") == "assistant":
                print("[Foundry] ✅ Réponse trouvée :", msg["content"])
                return msg["content"]

        print("[Foundry] ⚠ Aucun message assistant trouvé.")
        return "Désolé, je n’ai pas pu générer de réponse."

    except Exception as e:
        print("[Foundry] ❌ Exception non gérée :", e)
        return "Une erreur inattendue s’est produite lors de l’appel à Azure Foundry."
