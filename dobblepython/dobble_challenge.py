import math
import random
import time
import pygame

# Dobble Challenge - conversao de HTML/CSS/JavaScript para Python + Pygame
# Instale a dependencia com: pip install pygame
# Execute com: python dobble_challenge.py

pygame.init()

LARGURA, ALTURA = 1100, 720
FPS = 60

# Paleta original do jogo
FUNDO = (26, 26, 46)          # #1a1a2e
PAINEL = (22, 33, 62)         # #16213e
CARTA = (15, 52, 96)          # #0f3460
VERMELHO = (233, 69, 96)     # #e94560
VERDE = (46, 204, 113)       # #2ecc71
VERMELHO_ERRO = (231, 76, 60)
AMARELO = (241, 196, 15)
AZUL = (52, 152, 219)
BRANCO = (255, 255, 255)
CINZA = (204, 204, 204)

TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Dobble Challenge")
RELOGIO = pygame.time.Clock()

# O jogo original usa emojis. No Windows, Segoe UI Emoji costuma estar disponível.
# Se algum símbolo nao aparecer, instale uma fonte com suporte a emojis ou substitua
# os caracteres abaixo por imagens PNG.
FONTES_EMOJI = ["Segoe UI Emoji", "Noto Color Emoji", "Apple Color Emoji", "DejaVu Sans"]
FONTE_TEXTO = pygame.font.SysFont("Arial", 24)
FONTE_TEXTO_NEGRITO = pygame.font.SysFont("Arial", 24, bold=True)
FONTE_TITULO = pygame.font.SysFont("Arial", 42, bold=True)
FONTE_SUBTITULO = pygame.font.SysFont("Arial", 27)
FONTE_PEQUENA = pygame.font.SysFont("Arial", 18, bold=True)

def fonte_emoji(tamanho):
    for nome in FONTES_EMOJI:
        fonte = pygame.font.SysFont(nome, tamanho)
        if fonte:
            return fonte
    return pygame.font.SysFont("Arial", tamanho)

SIMBOLOS = [
    "🍏", "🐸", "🔋", "🌵", "🥑", "🥦", "🎾",
    "🍇", "🍆", "👾", "🔮", "😈", "🛼", "☂️",
    "⭐", "🍌", "🧀", "🔔", "👑", "🍋", "🐥",
    "🍎", "🚗", "🎈", "🥊", "🌶️", "🎯", "🧯",
    "🐬", "🧢", "💎", "🫐", "🌀", "🚙", "🧿",
    "🏀", "🎃", "📙", "🦊", "🥕", "🐯", "🥐",
    "💣", "🕷️", "🖤", "🎩", "🎥", "🎓", "🎬",
    "🎲", "⚽", "🐼", "⛵", "🥛", "🥚", "🪐", "🍦"
]

POSICOES = [
    (0, 0), (0, -75), (53, -53), (75, 0),
    (53, 53), (0, 75), (-53, 53), (-75, 0)
]
TAMANHOS = [26, 38, 52]

# Estados
MENU = "menu"
JOGO = "jogo"
RESULTADO = "resultado"
estado = MENU

qtd_cartas_modo = 55
monte = []
carta_atual = None
proxima_carta = None
simbolo_certo = None
alvos = []

acertos = 0
erros = 0
inicio_partida = 0.0
inicio_jogada = 0.0
tempos_jogadas = []
duracao_final = 0.0

efeito_tipo = None
efeito_inicio = 0.0
deslocamento_erro = 0

# Areas dos botoes
botao_facil = pygame.Rect(250, 390, 260, 72)
botao_normal = pygame.Rect(590, 390, 260, 72)
botao_reiniciar = pygame.Rect(350, 525, 190, 58)
botao_menu = pygame.Rect(560, 525, 190, 58)


def gerar_baralho(limite):
    """Gera um baralho de Dobble baseado no plano projetivo de ordem 7."""
    n = 7
    cartas = []

    primeira = [0]
    for i in range(1, n + 1):
        primeira.append(i)
    cartas.append(primeira)

    for j in range(n):
        carta = [0]
        for k in range(n):
            carta.append(n + 1 + n * j + k)
        cartas.append(carta)

    for i in range(n):
        for j in range(n):
            carta = [i + 1]
            for k in range(n):
                carta.append(n + 1 + n * k + (i * k + j) % n)
            cartas.append(carta)

    cartas = [c for c in cartas if len(set(c)) == len(c)]
    random.shuffle(cartas)
    cartas = cartas[:limite]

    return [
        {"ids": ids, "tamanhos": [random.choice(TAMANHOS) for _ in ids]}
        for ids in cartas
    ]


def iniciar_partida(qtd):
    global estado, qtd_cartas_modo, monte, carta_atual, proxima_carta
    global acertos, erros, inicio_partida, inicio_jogada, tempos_jogadas
    global efeito_tipo, alvos

    qtd_cartas_modo = qtd
    monte = gerar_baralho(qtd_cartas_modo)
    carta_atual = monte.pop()
    proxima_carta = None
    acertos = 0
    erros = 0
    tempos_jogadas = []
    inicio_partida = time.perf_counter()
    inicio_jogada = inicio_partida
    efeito_tipo = None
    alvos = []
    estado = JOGO
    preparar_rodada()


def preparar_rodada():
    global estado, proxima_carta, simbolo_certo, inicio_jogada, alvos, duracao_final

    alvos = []
    # Mantem o comportamento da versao original: ao acabar o monte, encerra.
    if len(monte) == 0:
        duracao_final = time.perf_counter() - inicio_partida
        estado = RESULTADO
        return

    proxima_carta = monte.pop()
    simbolos_da_atual = set(carta_atual["ids"])
    simbolo_certo = next((s for s in carta_atual["ids"] if s in proxima_carta["ids"]), None)
    inicio_jogada = time.perf_counter()

    centro_esquerdo = (350, 365)
    centro_direito = (750, 365)
    for i, ident in enumerate(proxima_carta["ids"]):
        dx, dy = POSICOES[i]
        x = centro_direito[0] + dx
        y = centro_direito[1] + dy
        tamanho = proxima_carta["tamanhos"][i]
        alvos.append({"x": x, "y": y, "r": tamanho * 0.7 + 7, "id": ident})


def texto(superficie, conteudo, fonte, cor, centro):
    imagem = fonte.render(str(conteudo), True, cor)
    superficie.blit(imagem, imagem.get_rect(center=centro))


def desenhar_botao(rect, cor, rotulo, fonte=FONTE_TEXTO_NEGRITO, cor_texto=BRANCO):
    pygame.draw.rect(TELA, cor, rect, border_radius=10)
    texto(TELA, rotulo, fonte, cor_texto, rect.center)


def desenhar_carta(cx, cy, carta, lado_esquerdo=False):
    pygame.draw.circle(TELA, CARTA, (cx, cy), 160)
    pygame.draw.circle(TELA, VERMELHO, (cx, cy), 160, 4)

    for i, ident in enumerate(carta["ids"]):
        dx, dy = POSICOES[i]
        x, y = cx + dx, cy + dy
        tamanho = carta["tamanhos"][i]
        simbolo = SIMBOLOS[ident]
        f = fonte_emoji(tamanho)
        superficie = f.render(simbolo, True, BRANCO)
        TELA.blit(superficie, superficie.get_rect(center=(x, y)))


def formatar_tempo(segundos):
    segundos = max(0, int(segundos))
    return f"{segundos // 60:02d}:{segundos % 60:02d}"


def desenhar_hud():
    pygame.draw.rect(TELA, PAINEL, pygame.Rect(90, 25, 920, 66), border_radius=10)
    texto(TELA, f"Acertos: {acertos}", FONTE_TEXTO_NEGRITO, VERDE, (205, 58))
    texto(TELA, f"Erros: {erros}", FONTE_TEXTO_NEGRITO, VERMELHO_ERRO, (410, 58))
    texto(TELA, f"Restantes: {len(monte)}", FONTE_TEXTO_NEGRITO, AMARELO, (635, 58))
    texto(TELA, f"Tempo: {formatar_tempo(time.perf_counter() - inicio_partida)}",
          FONTE_TEXTO_NEGRITO, AZUL, (865, 58))


def desenhar_menu():
    TELA.fill(FUNDO)
    painel = pygame.Rect(170, 165, 760, 420)
    pygame.draw.rect(TELA, PAINEL, painel, border_radius=18)
    # Sombra discreta
    sombra = pygame.Surface((painel.width + 30, painel.height + 30), pygame.SRCALPHA)
    pygame.draw.rect(sombra, (0, 0, 0, 90), sombra.get_rect(), border_radius=22)
    TELA.blit(sombra, (painel.x - 15, painel.y + 8))
    pygame.draw.rect(TELA, PAINEL, painel, border_radius=18)

    texto(TELA, "Dobble Challenge", FONTE_TITULO, VERMELHO, (LARGURA // 2, 255))
    texto(TELA, "Escolha a quantidade de cartas para começar:",
          FONTE_TEXTO, CINZA, (LARGURA // 2, 325))
    desenhar_botao(botao_facil, VERDE, "Fácil (20 Cartas)")
    desenhar_botao(botao_normal, VERMELHO, "Normal (55 Cartas)")


def desenhar_jogo():
    TELA.fill(FUNDO)
    desenhar_hud()

    # Efeito de erro: pequeno deslocamento horizontal e brilho vermelho.
    deslocamento = 0
    agora = time.perf_counter()
    if efeito_tipo == "erro":
        decorrido = agora - efeito_inicio
        if decorrido < 0.25:
            fase = decorrido / 0.25
            deslocamento = int(math.sin(fase * math.pi * 8) * (8 * (1 - fase)))
            camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            alpha = int(75 * (1 - fase))
            pygame.draw.rect(camada, (231, 76, 60, alpha), (0, 0, LARGURA, ALTURA), 7)
            TELA.blit(camada, (0, 0))

    if carta_atual:
        desenhar_carta(350 + deslocamento, 365, carta_atual, True)
    if proxima_carta:
        desenhar_carta(750 + deslocamento, 365, proxima_carta, False)

    if efeito_tipo == "acerto" and agora - efeito_inicio < 0.35:
        camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        alpha = int(75 * (1 - (agora - efeito_inicio) / 0.35))
        pygame.draw.rect(camada, (46, 204, 113, alpha), (0, 0, LARGURA, ALTURA), 6)
        TELA.blit(camada, (0, 0))


def desenhar_resultado():
    TELA.fill(FUNDO)
    painel = pygame.Rect(230, 100, 640, 540)
    pygame.draw.rect(TELA, PAINEL, painel, border_radius=16)

    media = "N/A"
    if tempos_jogadas:
        media = f"{sum(tempos_jogadas) / len(tempos_jogadas):.2f}s"

    texto(TELA, "Fim de Jogo!", FONTE_TITULO, BRANCO, (LARGURA // 2, 185))
    texto(TELA, f"Tempo Total: {formatar_tempo(duracao_final)}",
          FONTE_SUBTITULO, BRANCO, (LARGURA // 2, 265))
    texto(TELA, f"Acertos: {acertos}", FONTE_SUBTITULO, BRANCO, (LARGURA // 2, 315))
    texto(TELA, f"Erros: {erros}", FONTE_SUBTITULO, BRANCO, (LARGURA // 2, 365))
    texto(TELA, f"Média por Jogada: {media}", FONTE_TEXTO_NEGRITO,
          AMARELO, (LARGURA // 2, 425))

    desenhar_botao(botao_reiniciar, VERDE, "JOGAR DE NOVO", FONTE_PEQUENA)
    desenhar_botao(botao_menu, VERMELHO, "MENU INICIAL", FONTE_PEQUENA)


def processar_clique(pos):
    global estado, carta_atual, acertos, erros, efeito_tipo, efeito_inicio

    if estado == MENU:
        if botao_facil.collidepoint(pos):
            iniciar_partida(20)
        elif botao_normal.collidepoint(pos):
            iniciar_partida(55)

    elif estado == RESULTADO:
        if botao_reiniciar.collidepoint(pos):
            iniciar_partida(qtd_cartas_modo)
        elif botao_menu.collidepoint(pos):
            estado = MENU

    elif estado == JOGO:
        x, y = pos
        for alvo in alvos:
            distancia = math.hypot(x - alvo["x"], y - alvo["y"])
            if distancia < alvo["r"]:
                agora = time.perf_counter()
                if alvo["id"] == simbolo_certo:
                    efeito_tipo = "acerto"
                    efeito_inicio = agora
                    tempos_jogadas.append(agora - inicio_jogada)
                    acertos += 1
                    carta_atual = proxima_carta
                else:
                    efeito_tipo = "erro"
                    efeito_inicio = agora
                    erros += 1
                preparar_rodada()
                break


def main():
    global efeito_tipo
    executando = True

    while executando:
        RELOGIO.tick(FPS)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                executando = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                processar_clique(evento.pos)
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                if estado == JOGO or estado == RESULTADO:
                    # Retorna ao menu sem encerrar o programa.
                    globals()["estado"] = MENU

        if estado == MENU:
            desenhar_menu()
        elif estado == JOGO:
            desenhar_jogo()
        elif estado == RESULTADO:
            desenhar_resultado()

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
