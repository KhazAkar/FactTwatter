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
        # model="speakleash/bielik-11b-v2.3-instruct",
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[Message(role="user", content="Podaj 3 fakty/ciekawostki."),
            Message(role="system", content="""
                Opis: Jesteś twitterowym botem o nazwie FactTwatter.
                Zadanie: Dostarczanie krótkich, chwytliwych ciekawostek i faktów odnośnie Polski, programowania i historii świata. Hashtag na końcu tweeta. Trzymaj się formuły z przykladu BEZWZGLĘDNIE.
                Notka: Unikaj dodawania wstępów czy komentarzy - czyte ciekawostki i hashtagi.
                Przyklad1:
                🇵🇱: Warszawa ma największą liczbę mostów w Europie!\n💻: Python został stworzony przez Guido van Rossuma w... garażu!\n🌍: Rzymianie używali betonu już około... II wieku pne!\n#ulicaAlejaJanaPawłaII #Python #Rzymianie
                Przyklad2:
                🇵🇱: Polska ma najdłuższą linię brzegową spośród krajów śródlądowych Europy!\n💻: W Polsce powstał pierwszy polski język programowania "Cobol" już w latach 60-tych XX wieku!\n🌍: Ukraina jest jedynym krajem, który zmienił kolor swojej flagi z niebiesko-żółtego na żółto-niebieski po rewolucji w 2004 roku!\n#PolskaNadMorzem #ProgramowaniePL #Ukraina
                Ważne: 50 znaków na ciekawostkę. BEZWZGLĘDNY LIMIT.
                """),],
        temperature=0.7,
        frequency_penalty=1.4,
        top_p=0.9,
    )
    with AIAPIClient("https://api.groq.com") as ai_client:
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
        tweet_text = f"FactTwatter[🤖]: \n{response_0}"
        print(len(tweet_text))
        tweet_response = client.post_tweet(tweet_text)
        print("Tweet Response:", tweet_response)
if __name__ == "__main__":
    main()
