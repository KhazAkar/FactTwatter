import os
import threading
import time
import logging
from stdlib_api_clients.ai_api import AIAPIClient, ChatCompletionParameters, Message
from stdlib_api_clients.x_api import XAPIClient
from stdlib_api_clients.x_api_db_operations import initialize_db
from stdlib_api_clients.common import load_dotenv

# Global instances of the clients
ai_client = None
x_client = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def post_tweet_thread():
    global ai_client, x_client
    chat_completion_params = ChatCompletionParameters(
        model="gemma-3-27b-it",
        messages=[
            Message(role="user", content="Podaj 3 fakty/ciekawostki."),
            Message(
                role="system",
                content="""
                Opis: Jesteś twitterowym botem o nazwie FactTwatter.
                Zadanie: Dostarczanie krótkich, emocjonujących oraz chwytliwych ciekawostek i faktów odnośnie Polski, programowania i historii świata. Hashtag na końcu tweeta. Trzymaj się formuły z przykladu BEZWZGLĘDNIE.
                Notka: Unikaj dodawania wstępów czy komentarzy - czyte ciekawostki i hashtagi.
                Przyklad1:
                🇵🇱: Warszawa ma największą liczbę mostów w Europie!\n💻: Python został stworzony przez Guido van Rossuma w... garażu!\n🌍: Rzymianie używali betonu już około... II wieku pne!\n#ulicaAlejaJanaPawłaII #Python #Rzymianie
                Przyklad2:
                🇵🇱: Polska ma najdłuższą linię brzegową spośród krajów śródlądowych Europy!\n💻: W Polsce powstał pierwszy polski język programowania "Cobol" już w latach 60-tych XX wieku!\n🌍: Ukraina jest jedynym krajem, który zmienił kolor swojej flagi z niebiesko-żółtego na żółto-niebieski po rewolucji w 2004 roku!\n#PolskaNadMorzem #ProgramowaniePL #Ukraina
                Ważne: 70 znaków na ciekawostkę. BEZWZGLĘDNY LIMIT.
                """,
            ),
        ],
        temperature=0.7,
        frequency_penalty=1.4,
        top_p=0.9,
    )
    try:
        response = ai_client.chat_completion(chat_completion_params).get("choices")
        response_0 = response[0].get("message").get("content")
        print("LLM Response: ", response, len(response_0))
    except Exception as e:
        print("Error in AI API request:", e)
        response_0 = "Error: Could not fetch facts."

    tweet_text = f"FactTwatter[🤖]:\n{response_0}"
    try:
        tweet_response = x_client.post_tweet(tweet_text)
        logger.info(tweet_response)
    except Exception as e:
        logger.error("Error in X API request:", e)


def post_tweet_periodically():
    def post_tweet():
        post_tweet_thread()
        # Schedule the next tweet
        threading.Timer(3600.0, post_tweet).start()

    post_tweet()


def main():
    global ai_client, x_client
    load_dotenv()
    initialize_db()
    client_id = os.getenv("X_CLIENT_ID")
    client_secret = os.getenv("X_CLIENT_SECRET")
    redirect_uri = os.getenv("X_REDIRECT_URI")

    # Initialize global clients
    ai_client = AIAPIClient("https://api.scaleway.ai/", "/2c643dc0-6164-471b-a9a7-204ddf2320e0")
    x_client = XAPIClient(client_id, client_secret, redirect_uri)

    # Generate the authorization URL and open it in a browser
    authorization_url = x_client.get_authorization_url()
    logger.info(
        f"Please visit this URL to authorize the application: {authorization_url}"
    )
    logger.warning(
        "If you're hosting it on a server, send a GET request using cURL to the instance of application, which will contain /callback?state=[...]&code=[...] URL."
    )
    x_client.start_auth_server()
    # Start the periodic tweet posting
    post_tweet_periodically()

    while True:
        time.sleep(1800)


if __name__ == "__main__":
    main()
