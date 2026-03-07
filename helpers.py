import random
import string

UNICODE_ASCII_CHARACTER_SET = string.ascii_letters + string.digits


def generate_token(length: int = 43, chars=UNICODE_ASCII_CHARACTER_SET) -> str:
    """Generate random secret.

    Args:
        length (int, optional): size of the token. Defaults to 43.
        chars (_type_, optional): _description_. Defaults to UNICODE_ASCII_CHARACTER_SET.

    Returns:
        str: secret.
    """
    rand = random.SystemRandom()
    return "".join(rand.choice(chars) for _ in range(length))
