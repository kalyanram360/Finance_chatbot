# from ibm_watson import AssistantV2
# from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

# # Replace these with your own credentials
# API_KEY = 'mAKxjV4zdH2UWUiKLI1h3Kh5fKsNkGq-Liq-umDZY8qO'
# URL = 'https://api.au-syd.assistant.watson.cloud.ibm.com/instances/c4f06425-a429-425c-a58b-72d7e9784449'
# # ASSISTANT_ID = '2242e9f6-6a3f-40f4-9447-2220275f5449'
# ASSISTANT_ID = 'c4f06425-a429-425c-a58b-72d7e9784449' 

# # Setup authenticator and assistant client
# authenticator = IAMAuthenticator(API_KEY)
# assistant = AssistantV2(
#     version='2021-06-14',
#     authenticator=authenticator
# )
# assistant.set_service_url(URL)

# # Start a session
# session = assistant.create_session(assistant_id=ASSISTANT_ID).get_result()
# session_id = session['session_id']
# print(f"✅ Session started: {session_id}")

# try:
#     # Send a sample message to Watson
#     user_input = input("💬 You: ")
    
#     response = assistant.message(
#         assistant_id=ASSISTANT_ID,
#         session_id=session_id,
#         input={
#             'message_type': 'text',
#             'text': user_input
#         }
#     ).get_result()

#     # Extract and print the reply
#     messages = response.get("output", {}).get("generic", [])
#     for msg in messages:
#         if msg["response_type"] == "text":
#             print("🤖 Watson:", msg["text"])

# finally:
#     # Clean up
#     assistant.delete_session(assistant_id=ASSISTANT_ID, session_id=session_id)
#     print("❎ Session closed.")


from ibm_watson import AssistantV2
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

# ✅ Fill in your actual details here
API_KEY = 'mAKxjV4zdH2UWUiKLI1h3Kh5fKsNkGq-Liq-umDZY8qO'
URL = 'https://api.au-syd.assistant.watson.cloud.ibm.com'  # ✅ Do NOT add /instances
ASSISTANT_ID = '2242e9f6-6a3f-40f4-9447-2220275f5449'  # ✅ From Watson Assistant UI > Settings

# Auth setup
authenticator = IAMAuthenticator(API_KEY)
assistant = AssistantV2(
    version='2021-06-14',  # or '2024-08-25', if your SDK supports it
    authenticator=authenticator
)
assistant.set_service_url(URL)

# Create session
try:
    session = assistant.create_session(assistant_id=ASSISTANT_ID).get_result()
    session_id = session['session_id']
    print(f"✅ Session started: {session_id}")

    # Send message
    user_input = input("💬 You: ")
    response = assistant.message(
        assistant_id=ASSISTANT_ID,
        session_id=session_id,
        input={'message_type': 'text', 'text': user_input}
    ).get_result()

    for msg in response.get("output", {}).get("generic", []):
        if msg["response_type"] == "text":
            print("🤖 Watson:", msg["text"])

finally:
    assistant.delete_session(assistant_id=ASSISTANT_ID, session_id=session_id)
    print("❎ Session closed.")
