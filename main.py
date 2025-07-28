import threading
import os
from stdlib_api_clients.ai_api import AIAPIClient, ChatCompletionParameters, Message
from stdlib_api_clients.x_api import XAPIClient
from stdlib_api_clients.x_api_db_operations import initialize_db
from stdlib_api_clients.common import load_dotenv


def main():
    load_dotenv()
    initialize_db()
    client_id = os.getenv("X_CLIENT_ID")
    client_secret = os.getenv("X_CLIENT_SECRET")
    redirect_uri = os.getenv("X_REDIRECT_URI")
    chat_completion_params = ChatCompletionParameters(
        model="speakleash/bielik-11b-v2.3-instruct",
        messages=[Message(role="user", content="Podaj 3 krótkie, chwytliwe fakty. Pierwszy odnonie Polski, drugi odnośnie programowania a trzeci odnośnie historii świata. [WAŻNE] Limit tokenów to 200.[/WAŻNE]. Każdy fakt/ciekawostkę, zakończ odpowiadającym hashtagiem."),
            Message(role="system", content="Jesteś twitterowym botem o nazwie FactTwatter. Twoim zadaniem jest podawać krótkie, chwytliwe, czasem niewygodne/kontrowersyjne ciekawostki ze świata Polski, programowania i historii.")],
        temperature=0.7,
        max_tokens=200,
        frequency_penalty=1.2,
        top_p=0.9,
    )
    with AIAPIClient("https://integrate.api.nvidia.com") as ai_client:
        response = ai_client.chat_completion(chat_completion_params).get("choices")
        response_0 = response[0].get("message").get("content")
        print("LLM Response: ", response, len(response_0))
    with XAPIClient(client_id, client_secret, redirect_uri) as client:
        # Generate the authorization URL and open it in a browser
        authorization_url = client.get_authorization_url()
        print(
            f"Please visit this URL to authorize the application: {authorization_url}"
        )
        callback_uri = input("Enter the callback URI from browser: ")
        authorization_code, state = client.extract_code_and_state(callback_uri)
        token_response = client.exchange_code_for_token(authorization_code, state)
        print("Access Token Response:", token_response)
        # Post a tweet
        tweet_text = f"FactTwatter[🤖]: {response}"
        tweet_response = client.post_tweet(tweet_text)
        print("Tweet Response:", tweet_response)
if __name__ == "__main__":
    main()
