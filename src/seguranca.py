"""Hash de senhas com salt individual e PBKDF2 da biblioteca padrão."""

import hashlib
import hmac
import secrets

ITERACOES = 600_000
PREFIXO = "pbkdf2_sha256$"


def gerar_hash(senha):
    if not isinstance(senha, str) or not senha:
        raise ValueError("Informe uma senha.")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), salt.encode("ascii"), ITERACOES
    ).hex()
    return f"{PREFIXO}{ITERACOES}${salt}${digest}"


def verificar_senha(senha, senha_hash):
    try:
        algoritmo, iteracoes, salt, digest = senha_hash.split("$")
        if algoritmo != "pbkdf2_sha256" or int(iteracoes) != ITERACOES:
            return False
        calculado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode("utf-8"), salt.encode("ascii"), int(iteracoes)
        ).hex()
        return hmac.compare_digest(calculado, digest)
    except (ValueError, TypeError, AttributeError, UnicodeError):
        return False
