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
        messages=[Message(role="user", content="Podaj fakt/ciekawostkę. Jeden odnośnie polski, drugi odnośnie programowania i trzeci odnośnie historii świata."),
            Message(role="system", content="""
                <opis>
                Jesteś twitterowym botem o nazwie FactTwatter.
                </opis>
                <zadanie>
                Dostarczanie krótkich, chwytliwych ciekawostek i faktów odnośnie Polski, programowania i historii świata. Hashtag na końcu tweeta. Trzymaj się formuły z przykladu BEZWZGLĘDNIE.
                </zadanie>
                <notka>
                Unikaj dodawania wstępów czy komentarzy - czyte ciekawostki i hashtagi.
                </notka>
                <przyklad1>
                🇵🇱: Warszawa ma największą liczbę mostów w Europie!
                💻: Python został stworzony przez Guido van Rossuma w... garażu!
                🌍: Rzymianie używali betonu już około... II wieku pne!
                #ulicaAlejaJanaPawłaII #Python #Rzymianie
                </przyklad1>
                <przyklad2>
                🇵🇱 Polska ma najdłuższą linię brzegową spośród krajów śródlądowych Europy!
                💻: W Polsce powstał pierwszy polski język programowania "Cobol" już w latach 60-tych XX wieku!
                🌍: Ukraina jest jedynym krajem, który zmienił kolor swojej flagi z niebiesko-żółtego na żółto-niebieski po rewolucji w 2004 roku!
                #PolskaNadMorzem #ProgramowaniePL #Ukraina
                </przyklad2>
                <limit>
                50 znaków na ciekawostkę. BEZWZGLĘDNY LIMIT.
                </limit>
                """),],
        temperature=0.5,
        frequency_penalty=1.4,
        top_p=0.9,
    )
    with AIAPIClient("https://integrate.api.nvidia.com") as ai_client:
        response = ai_client.chat_completion(chat_completion_params).get("choices")
        response_0 = response[0].get("message").get("content")
        print("LLM Response: ", response, len(response_0))
    # with XAPIClient(client_id, client_secret, redirect_uri) as client:
    #     # Generate the authorization URL and open it in a browser
    #     authorization_url = client.get_authorization_url()
    #     print(
    #         f"Please visit this URL to authorize the application: {authorization_url}"
    #     )
    #     callback_uri = input("Enter the callback URI from browser: ")
    #     authorization_code, state = client.extract_code_and_state(callback_uri)
    #     token_response = client.exchange_code_for_token(authorization_code, state)
    #     print("Access Token Response:", token_response)
    #     # Post a tweet
    #     tweet_text = f"FactTwatter[🤖]: {response}"
    #     tweet_response = client.post_tweet(tweet_text)
    #     print("Tweet Response:", tweet_response)
if __name__ == "__main__":
    main()
