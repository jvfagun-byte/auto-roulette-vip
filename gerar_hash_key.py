"""
Utilitário simples para gerar o hash SHA-256 de uma nova key para o app Android.
Depois, cole o hash gerado em ALLOWED_KEY_HASHES no arquivo main.py.
"""

import hashlib


def main():
    chave = input("Digite a nova key desejada: ").strip()
    if not chave:
        print("Key vazia. Nada gerado.")
        return
    h = hashlib.sha256(chave.encode("utf-8")).hexdigest()
    print("\nHash SHA-256 gerado:")
    print(h)
    print('\nCole em ALLOWED_KEY_HASHES no main.py assim:')
    print(f'    "{h}",')


if __name__ == "__main__":
    main()
