from scapy.all import *
import socket


'''

       d8888                                             d8888               888                 
      d88888                                            d88888               888                 
     d88P888                                           d88P888               888                 
    d88P 888 88888b.   8888b.        .d88b.           d88P 888 88888b.   .d88888 888d888 .d88b.  
   d88P  888 888 "88b     "88b      d8P  Y8b         d88P  888 888 "88b d88" 888 888P"  d8P  Y8b 
  d88P   888 888  888 .d888888      88888888        d88P   888 888  888 888  888 888    88888888 
 d8888888888 888  888 888  888      Y8b.           d8888888888 888  888 Y88b 888 888    Y8b.     
d88P     888 888  888 "Y888888       "Y8888       d88P     888 888  888  "Y88888 888     "Y8888  

'''
                                                                                                 
                                                                                                 

BITS_INICIO = "1010"
NUMERO_MAGICO = "11011101"
BITS_FIM = "1111"

mensagem = bytearray(
    b"\b\t\n\v\f\r\016\017\020\021\022\023\024\025\026\027\030\031\032\033\034\035\036\037 !\"#$%&'()*+,-./01234567"
)

RESET = "\033[0m"
NEGRITO = "\033[1m"
VERDE = "\033[92m"
VERMELHO = "\033[91m"
CIANO = "\033[96m"


def mostrar_payload(payload, quantidade=10):
    if len(payload) <= quantidade * 2:
        return str(payload)

    inicio = payload[:quantidade]
    fim = payload[-quantidade:]

    return f"bytearray({bytes(inicio)!r} ... {bytes(fim)!r})"


def gerar_tamanho(mensagem_escondida):
    tamanho = len(mensagem_escondida)
    return f"{tamanho:08b}"


def mensagem_para_bits(mensagem_escondida):
    bits = ""
    for caractere in mensagem_escondida:
        bits += f"{ord(caractere):08b}"

    return bits


def inserir_mensagem(mensagem_escondida):
    print(f"\n{NEGRITO}========== INSERÇÃO =========={RESET}")

    tamanho_bits = gerar_tamanho(mensagem_escondida)
    mensagem_bits = mensagem_para_bits(mensagem_escondida)

    protocolo = BITS_INICIO + NUMERO_MAGICO + tamanho_bits + mensagem_bits + BITS_FIM

    print(f"| Mensagem: {CIANO}{mensagem_escondida}{RESET}")
    print(f"| Tamanho: {CIANO}{len(mensagem_escondida)}{RESET}")
    print(f"| Tamanho em bits: {CIANO}{tamanho_bits}{RESET}")
    print(f"| Mensagem em bits: {CIANO}{mensagem_bits}{RESET}")
    print(f"| Protocolo: {CIANO}{protocolo}{RESET}")

    quantidade_bytes = (len(protocolo) + 1) // 2

    if quantidade_bytes > len(mensagem):
        print(f"{VERMELHO}| ERRO: Mensagem muito grande para o payload.{RESET}")
        raise ValueError("Mensagem muito grande para o payload.")

    payload = bytearray(mensagem)
    inicio = len(payload) - quantidade_bytes

    for i in range(quantidade_bytes):
        posicao_bits = i * 2
        dois_bits = protocolo[posicao_bits:posicao_bits + 2]

        if len(dois_bits) == 1:
            dois_bits += "0"

        valor = int(dois_bits, 2)

        payload[inicio + i] &= 0b11111100
        payload[inicio + i] |= valor

    print(f"{VERDE}| Mensagem inserida com sucesso!{RESET}")

    return payload


def extrair_mensagem(payload):
    print(f"\n{NEGRITO}========== EXTRAÇÃO =========={RESET}")

    bits = ""

    for byte in payload:
        bits += f"{byte & 0b11:02b}"

    print("| Bits extraídos:")
    print(f"{CIANO}{bits}{RESET}")

    inicio = bits.find(BITS_INICIO)

    if inicio == -1:
        print(f"{VERMELHO}| ERRO: início da mensagem não encontrado.{RESET}")
        return None
    print(f"{VERDE}| INÍCIO DA MENSAGEM CONFIRMADO (posição {inicio}){RESET}")

    posicao = inicio + len(BITS_INICIO)

    if bits[posicao:posicao + len(NUMERO_MAGICO)] != NUMERO_MAGICO:
        print(f"{VERMELHO}| ERRO: número mágico inválido.{RESET}")
        return None
    print(f"{VERDE}| NÚMERO MÁGICO CONFIRMADO{RESET}")

    posicao += len(NUMERO_MAGICO)
    tamanho_bits = bits[posicao:posicao + 8]
    tamanho = int(tamanho_bits, 2)

    print(f"| Tamanho em bits: {CIANO}{tamanho_bits}{RESET}")
    print(f"| Tamanho da mensagem: {CIANO}{tamanho}{RESET}")

    posicao += 8

    quantidade_bits = tamanho * 8
    mensagem_bits = bits[posicao:posicao + quantidade_bits]

    print(f"| Bits da mensagem: {CIANO}{mensagem_bits}{RESET}")

    if len(mensagem_bits) != quantidade_bits:
        print(f"{VERMELHO}| ERRO: mensagem incompleta.{RESET}")
        return None

    mensagem_extraida = ""

    for i in range(0, len(mensagem_bits), 8):
        byte = mensagem_bits[i:i + 8]
        caractere = chr(int(byte, 2))
        mensagem_extraida += caractere

    posicao += quantidade_bits

    if bits[posicao:posicao + len(BITS_FIM)] != BITS_FIM:
        print(f"{VERMELHO}| ERRO: bits de fim não encontrados.{RESET}")
        return None

    print(f"{VERDE}| BITS DE FIM CONFIRMADOS{RESET}")

    return mensagem_extraida


mensagem_escondida = "AcK"

payload_modificado = inserir_mensagem(mensagem_escondida)

print(f"\n{NEGRITO}========== PAYLOAD =========={RESET}")

print(f"\nPayload original:")
print(f"{CIANO}{mostrar_payload(mensagem)}{RESET}")

print(f"\nPayload modificado:")
print(f"{CIANO}{mostrar_payload(payload_modificado)}{RESET}")

mensagem_extraida = extrair_mensagem(payload_modificado)

print(f"\n{NEGRITO}========== RESULTADO =========={RESET}")

if mensagem_extraida is not None:
    print(f"Mensagem extraída: {VERDE}{mensagem_extraida}{RESET}")

    if mensagem_extraida == mensagem_escondida:
        print(f"{VERDE}{NEGRITO}>> MENSAGEM VALIDADA COM SUCESSO!{RESET}")
    else:
        print(f"{VERMELHO}>> A mensagem extraída é diferente{RESET}")
else:
    print(f"{VERMELHO}>> Não foi possível extrair a mensagem{RESET}")