# import bcrypt
# from streamlit_authenticator import Hasher

# passwords = ["abc123","def123"]



# hash_pw = []

# for pw in passwords:
#     hash_pw.append(hash_password(pw))

# print(f"{hash_pw=}")

from services.db.crud import fetch_user_credentials

credentials = fetch_user_credentials()

print(f"{credentials=}")