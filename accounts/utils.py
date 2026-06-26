import secrets
import string


def generate_otp(length=6):

    characters = (
        string.ascii_uppercase +
        string.digits
    )

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )