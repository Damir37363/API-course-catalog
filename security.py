from pwdlib import PasswordHash

# Argon2id with the library's recommended parameters
password_hash = PasswordHash.recommended()

# Verified even when the e-mail does not exist: equal time for both cases
DUMMY_HASH = password_hash.hash("not-a-real-password")
