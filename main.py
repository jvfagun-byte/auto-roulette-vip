"""
AUTO ROULETTE VIP V2 — Versão Android (Kivy) com proteção por Key local (SHA-256)
================================================================================

Requer apenas Python stdlib + Kivy (ideal para compilar APK com Buildozer / GitHub Actions).

Key padrão de exemplo: VIP-EMPEROR-2026
Para trocar a key, rode `python gerar_hash_key.py` no PC ou Python online,
copie o hash SHA-256 gerado e cole em ALLOWED_KEY_HASHES abaixo.
"""

import hashlib
import json
import math
import os
import threading
from collections import Counter, defaultdict
from itertools import combinations
from typing import Dict, List, Tuple

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

# --- PROTEÇÃO POR KEY (SHA-256) ---
# Hash padrão correspondente à chave: VIP-EMPEROR-2026
ALLOWED_KEY_HASHES = {
    "2f757413a332422376a19186fea8bc0a6621ed2687de01bf42c5837cda008426",
}


def sha256_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.strip().encode("utf-8")).hexdigest()


# --- PALETA EMPEROR THEME (RGBA 0..1) ---
def hex_rgba(h: str, a: float = 1.0) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)


COLOR_BG = hex_rgba("#0D0814")
COLOR_SURFACE = hex_rgba("#1A1025")
COLOR_SURFACE_ALT = hex_rgba("#241634")
COLOR_ACCENT = hex_rgba("#D4AF37")
COLOR_TEXT = hex_rgba("#E0E0E0")
COLOR_TEXT_DIM = hex_rgba("#9E9E9E")
COLOR_SUCCESS = hex_rgba("#00C853")
COLOR_WARNING = hex_rgba("#FFAB00")
COLOR_DANGER = hex_rgba("#D50000")
COLOR_INFO = hex_rgba("#9C27B0")
COLOR_BLACK_TEXT = hex_rgba("#111111")

COR_VERMELHO = hex_rgba("#C62828")
COR_PRETO = hex_rgba("#212121")
COR_VERDE = hex_rgba("#2E7D32")

MAPA_CORES = {
    0: COR_VERDE,
    1: COR_VERMELHO, 3: COR_VERMELHO, 5: COR_VERMELHO, 7: COR_VERMELHO,
    9: COR_VERMELHO, 12: COR_VERMELHO, 14: COR_VERMELHO, 16: COR_VERMELHO, 18: COR_VERMELHO,
    19: COR_VERMELHO, 21: COR_VERMELHO, 23: COR_VERMELHO, 25: COR_VERMELHO, 27: COR_VERMELHO,
    30: COR_VERMELHO, 32: COR_VERMELHO, 34: COR_VERMELHO, 36: COR_VERMELHO,
}
for _i in range(1, 37):
    if _i not in MAPA_CORES:
        MAPA_CORES[_i] = COR_PRETO

VIZINHOS_MESTRE = {
    0: [36, 34, 30, 16], 1: [29, 34, 21, 28], 2: [29, 11, 10, 2], 3: [13, 33, 20, 27],
    4: [36, 32, 25, 0], 5: [16, 5, 9, 1], 6: [26, 20, 11, 32], 7: [19, 14, 31, 35],
    8: [0, 14, 29, 11], 9: [27, 13, 11, 23], 10: [2, 30, 11, 35], 11: [6, 29, 2, 22],
    12: [19, 10, 27, 14], 13: [8, 17, 4, 26], 14: [30, 28, 32, 4], 15: [21, 27, 7, 0],
    16: [5, 4, 12, 27], 17: [12, 13, 36, 10], 18: [12, 28, 36, 35], 19: [6, 8, 10, 17],
    20: [7, 22, 0, 6], 21: [32, 17, 18, 9], 22: [13, 7, 0, 1], 23: [33, 3, 22, 35],
    24: [15, 24, 36, 17], 25: [29, 11, 27, 18], 26: [12, 32, 6, 11], 27: [22, 14, 2, 25],
    28: [15, 10, 29, 2], 29: [7, 13, 8, 19], 30: [16, 21, 18, 5], 31: [33, 11, 28, 36],
    32: [24, 30, 4, 35], 33: [0, 17, 29, 13], 34: [2, 20, 32, 6], 35: [19, 28, 11, 13],
    36: [36, 5, 32, 25],
}

VIZINHOS_BASE = {
    0: [10, 20, 30], 1: [17, 7], 2: [2, 22], 3: [3, 33], 4: [21, 9], 5: [25, 15, 35],
    6: [20, 17, 7], 7: [7, 17, 27, 20], 8: [30, 0, 20], 9: [9, 19], 10: [0, 20, 30],
    11: [30, 0, 20], 12: [33, 15], 13: [20, 7], 14: [17, 7], 15: [9, 5, 35],
    16: [3, 33], 17: [17, 20, 7], 18: [2, 22], 19: [19, 9], 20: [17, 7],
    21: [2, 22], 22: [2, 22], 23: [0, 10], 24: [35, 15, 25], 25: [20, 22],
    26: [0, 10, 30], 27: [17, 7, 20], 28: [7, 17, 20], 29: [7, 17, 20],
    30: [0, 20, 30], 31: [9, 19], 32: [0, 10, 20, 30], 33: [3, 33],
    34: [7, 20], 35: [3, 13, 33, 15], 36: [20, 30],
}

ROLETA_ORDEM = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5,
    24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
]
ROLETA_POS = {num: idx for idx, num in enumerate(ROLETA_ORDEM)}
VIZINHOS_RODA_1 = {
    num: {ROLETA_ORDEM[(ROLETA_POS[num] - 1) % 37], ROLETA_ORDEM[(ROLETA_POS[num] + 1) % 37]}
    for num in range(37)
}
COBERTURA_RODA_1 = {num: VIZINHOS_RODA_1[num] | {num} for num in range(37)}


def distancia_roda(a: int, b: int) -> int:
    d = abs(ROLETA_POS[a] - ROLETA_POS[b])
    return min(d, 37 - d)


# --- MOTOR DE INTELIGÊNCIA V2 ---
class AutoRouletteVipBrainV2:
    NUM_COUNT = 37
    BASE_PROB = 1.0 / 37.0

    def __init__(self, alpha: float = 0.5, janela_momentum: int = 60, janela_ciclo: int = 400):
        self.alpha = alpha
        self.janela_momentum = janela_momentum
        self.janela_ciclo = janela_ciclo
        self.matrix = defaultdict(lambda: defaultdict(float))
        self.matrix_2ordem = defaultdict(lambda: defaultdict(float))
        self.matrix_3ordem = defaultdict(lambda: defaultdict(float))
        self.matrix_4ordem = defaultdict(lambda: defaultdict(float))
        self.freq_global = Counter()
        self.historico: List[int] = []
        self.posicoes = defaultdict(list)
        self.total_giros = 0
        self.sucessos_ordens: List[Tuple[int, int, int, int]] = []

    @staticmethod
    def _top_k_keys(seq: Dict[int, float], k: int = 4) -> set:
        if not seq:
            return set()
        return {n for n, _ in sorted(seq.items(), key=lambda item: item[1], reverse=True)[:k]}

    @staticmethod
    def _decay_dict(d: Dict[int, float], factor: float):
        for target in d:
            d[target] *= factor

    def registrar(self, num: int):
        if self.historico:
            ultimo = self.historico[-1]
            h1 = 1 if num in self._top_k_keys(self.matrix.get(ultimo, {}), 4) else 0
            h2 = 0
            if len(self.historico) >= 2:
                par = (self.historico[-2], ultimo)
                h2 = 1 if num in self._top_k_keys(self.matrix_2ordem.get(par, {}), 4) else 0
            h3 = 0
            if len(self.historico) >= 3:
                tri = (self.historico[-3], self.historico[-2], ultimo)
                h3 = 1 if num in self._top_k_keys(self.matrix_3ordem.get(tri, {}), 4) else 0
            h4 = 0
            if len(self.historico) >= 4:
                quad = (self.historico[-4], self.historico[-3], self.historico[-2], ultimo)
                h4 = 1 if num in self._top_k_keys(self.matrix_4ordem.get(quad, {}), 4) else 0

            self.sucessos_ordens.append((h1, h2, h3, h4))
            if len(self.sucessos_ordens) > self.janela_momentum:
                self.sucessos_ordens.pop(0)

            self._decay_dict(self.matrix[ultimo], 0.995)
            self.matrix[ultimo][num] += 1.0
            if len(self.historico) >= 2:
                par = (self.historico[-2], ultimo)
                self._decay_dict(self.matrix_2ordem[par], 0.99)
                self.matrix_2ordem[par][num] += 1.0
            if len(self.historico) >= 3:
                trinca = (self.historico[-3], self.historico[-2], ultimo)
                self._decay_dict(self.matrix_3ordem[trinca], 0.985)
                self.matrix_3ordem[trinca][num] += 1.0
            if len(self.historico) >= 4:
                quad = (self.historico[-4], self.historico[-3], self.historico[-2], ultimo)
                self._decay_dict(self.matrix_4ordem[quad], 0.98)
                self.matrix_4ordem[quad][num] += 1.0

        idx = len(self.historico)
        self.historico.append(num)
        self.posicoes[num].append(idx)
        self.freq_global[num] += 1
        self.total_giros += 1

    def _prob_suavizada(self, seq: Dict[int, float], total: float, n: int) -> float:
        denom = total + (self.alpha * self.NUM_COUNT)
        if denom <= 0:
            return self.BASE_PROB
        return (seq.get(n, 0.0) + self.alpha) / denom

    def _momentum_rates(self) -> Tuple[float, float, float, float]:
        if not self.sucessos_ordens:
            base = 4.0 / 37.0
            return (base, base, base, base)
        denom = len(self.sucessos_ordens)
        return (
            sum(s[0] for s in self.sucessos_ordens) / denom,
            sum(s[1] for s in self.sucessos_ordens) / denom,
            sum(s[2] for s in self.sucessos_ordens) / denom,
            sum(s[3] for s in self.sucessos_ordens) / denom,
        )

    def _get_bonus_ciclo(self, n: int, hist_len: int) -> float:
        ocorrencias = self.posicoes.get(n, [])
        if len(ocorrencias) < 3:
            return 0.0
        limite = hist_len - self.janela_ciclo
        recentes = [idx for idx in ocorrencias if idx >= limite]
        if len(recentes) < 3:
            return 0.0
        ciclos = [recentes[i] - recentes[i - 1] for i in range(1, len(recentes))]
        media_c = sum(ciclos) / len(ciclos)
        var_c = sum((c - media_c) ** 2 for c in ciclos) / len(ciclos)
        std_c = (var_c ** 0.5) + 0.001
        distancia = (hist_len - 1) - recentes[-1]
        z_score = abs(distancia - media_c) / std_c
        if z_score <= 0.4:
            return 1.2
        if z_score <= 0.8:
            return 0.6
        return 0.0

    def _get_heat_map(self) -> dict:
        if len(self.historico) < 10:
            return {}
        recentes = self.historico[-40:]
        heat = defaultdict(float)
        n_rec = len(recentes)
        for i, n in enumerate(recentes):
            peso_seq = math.exp((i - n_rec) / 10.0)
            p = ROLETA_POS.get(n)
            if p is None:
                continue
            heat[n] += 1.0 * peso_seq
            heat[ROLETA_ORDEM[(p + 1) % 37]] += 0.6 * peso_seq
            heat[ROLETA_ORDEM[(p - 1) % 37]] += 0.6 * peso_seq
            heat[ROLETA_ORDEM[(p + 2) % 37]] += 0.3 * peso_seq
            heat[ROLETA_ORDEM[(p - 2) % 37]] += 0.3 * peso_seq
        if not heat:
            return {}
        max_heat = max(heat.values())
        return {k: (v / max_heat) for k, v in heat.items()}

    @staticmethod
    def _get_bonus_fisico(de: int, para: int) -> float:
        dist = distancia_roda(de, para)
        if dist == 1:
            return 0.8
        if dist == 2:
            return 0.4
        if dist == 3:
            return 0.2
        return 0.0

    def _calcular_scores(self, ultimo_num: int, vizinhos_fixos: List[int] = None, usar_bonus_mestre: bool = False) -> List[Tuple[int, float]]:
        seq1 = self.matrix.get(ultimo_num, {})
        t1 = sum(seq1.values())
        seq2 = {}; t2 = 0.0
        if len(self.historico) >= 2:
            seq2 = self.matrix_2ordem.get((self.historico[-2], self.historico[-1]), {})
            t2 = sum(seq2.values())
        seq3 = {}; t3 = 0.0
        if len(self.historico) >= 3:
            seq3 = self.matrix_3ordem.get((self.historico[-3], self.historico[-2], self.historico[-1]), {})
            t3 = sum(seq3.values())
        seq4 = {}; t4 = 0.0
        if len(self.historico) >= 4:
            seq4 = self.matrix_4ordem.get((self.historico[-4], self.historico[-3], self.historico[-2], self.historico[-1]), {})
            t4 = sum(seq4.values())

        c1 = t1 / (t1 + 4.0) if t1 > 0 else 0.0
        c2 = t2 / (t2 + 6.0) if t2 > 0 else 0.0
        c3 = t3 / (t3 + 10.0) if t3 > 0 else 0.0
        c4 = t4 / (t4 + 14.0) if t4 > 0 else 0.0

        m1, m2, m3, m4 = self._momentum_rates()
        w1 = (1.0 + max(0.0, m1 - 0.108) * 6.0) * c1
        w2 = (1.5 + max(0.0, m2 - 0.108) * 8.0) * c2
        w3 = (2.0 + max(0.0, m3 - 0.108) * 10.0) * c3
        w4 = (2.5 + max(0.0, m4 - 0.108) * 12.0) * c4

        setor_calor = self._get_heat_map()
        total_global = max(1, self.total_giros)
        hist_len = len(self.historico)
        viz_set = set(vizinhos_fixos) if (usar_bonus_mestre and vizinhos_fixos) else set()

        scores: List[Tuple[int, float]] = []
        for n in range(self.NUM_COUNT):
            p1 = self._prob_suavizada(seq1, t1, n)
            p2 = self._prob_suavizada(seq2, t2, n)
            p3 = self._prob_suavizada(seq3, t3, n)
            p4 = self._prob_suavizada(seq4, t4, n)
            soma_pesos = w1 + w2 + w3 + w4
            prob_markov = ((p1 * w1) + (p2 * w2) + (p3 * w3) + (p4 * w4)) / soma_pesos if soma_pesos > 0 else self.BASE_PROB

            markov_score = prob_markov * 100.0
            global_prob = ((self.freq_global[n] + self.alpha) / (total_global + self.alpha * self.NUM_COUNT)) * 100.0
            bonus_fisico = self._get_bonus_fisico(ultimo_num, n)
            bonus_setor = setor_calor.get(n, 0.0) * 1.2
            bonus_mestre = 1.5 if n in viz_set else 0.0
            bonus_ciclo = self._get_bonus_ciclo(n, hist_len)

            score = (markov_score * 1.8) + (global_prob * 0.4) + bonus_fisico + bonus_setor + bonus_ciclo + bonus_mestre
            scores.append((n, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores

    def prever(self, ultimo_num: int, vizinhos_fixos: List[int] = None, usar_bonus_mestre: bool = False, diversificar_roda: bool = True, k: int = 4) -> List[Tuple[int, float]]:
        if self.total_giros == 0:
            return []
        candidatos = self._calcular_scores(ultimo_num, vizinhos_fixos=vizinhos_fixos, usar_bonus_mestre=usar_bonus_mestre)
        if not diversificar_roda:
            return candidatos[:k]

        escolhidos: List[Tuple[int, float]] = []
        cobertos = set()
        for num, score in candidatos:
            if len(escolhidos) >= k:
                break
            if len(COBERTURA_RODA_1[num] - cobertos) == 3:
                escolhidos.append((num, score))
                cobertos.update(COBERTURA_RODA_1[num])

        if len(escolhidos) < k:
            ja = {n for n, _ in escolhidos}
            for num, score in candidatos:
                if len(escolhidos) >= k:
                    break
                if num not in ja:
                    escolhidos.append((num, score))
                    ja.add(num)
        return escolhidos

    def reconstruir(self, historico: List[int]):
        self.matrix.clear()
        self.matrix_2ordem.clear()
        self.matrix_3ordem.clear()
        self.matrix_4ordem.clear()
        self.freq_global.clear()
        self.historico.clear()
        self.posicoes.clear()
        self.sucessos_ordens.clear()
        self.total_giros = 0
        for num in historico:
            self.registrar(num)

    def exportar(self):
        return {
            "version": 2,
            "matrix": {str(k): {str(sk): sv for sk, sv in v.items()} for k, v in self.matrix.items()},
            "matrix_2o": {f"{k[0]},{k[1]}": {str(sk): sv for sk, sv in v.items()} for k, v in self.matrix_2ordem.items()},
            "matrix_3o": {f"{k[0]},{k[1]},{k[2]}": {str(sk): sv for sk, sv in v.items()} for k, v in self.matrix_3ordem.items()},
            "matrix_4o": {f"{k[0]},{k[1]},{k[2]},{k[3]}": {str(sk): sv for sk, sv in v.items()} for k, v in self.matrix_4ordem.items()},
            "freq": {str(k): v for k, v in self.freq_global.items()},
            "historico": self.historico[-self.janela_ciclo:],
            "sucessos_ordens": [list(s) for s in self.sucessos_ordens],
            "total_giros": self.total_giros,
        }

    def importar(self, dados):
        try:
            self.matrix.clear()
            for k, v in dados.get("matrix", {}).items():
                for sk, sv in v.items():
                    self.matrix[int(k)][int(sk)] = float(sv)
            self.matrix_2ordem.clear()
            for k_str, v in dados.get("matrix_2o", {}).items():
                k = tuple(map(int, k_str.split(",")))
                for sk, sv in v.items():
                    self.matrix_2ordem[k][int(sk)] = float(sv)
            self.matrix_3ordem.clear()
            for k_str, v in dados.get("matrix_3o", {}).items():
                k = tuple(map(int, k_str.split(",")))
                for sk, sv in v.items():
                    self.matrix_3ordem[k][int(sk)] = float(sv)
            self.matrix_4ordem.clear()
            for k_str, v in dados.get("matrix_4o", {}).items():
                k = tuple(map(int, k_str.split(",")))
                for sk, sv in v.items():
                    self.matrix_4ordem[k][int(sk)] = float(sv)

            self.freq_global = Counter({int(k): v for k, v in dados.get("freq", {}).items()})
            self.historico = list(dados.get("historico", []))
            self.total_giros = int(dados.get("total_giros", len(self.historico)))
            self.sucessos_ordens = [tuple(s) for s in dados.get("sucessos_ordens", [])][-self.janela_momentum:]
            self.posicoes.clear()
            for i, n in enumerate(self.historico):
                self.posicoes[n].append(i)
        except Exception:
            pass


# --- COMPONENTES VISUAIS KIVY ---
class CardBox(BoxLayout):
    def __init__(self, bg_color=COLOR_SURFACE, radius=dp(10), **kwargs):
        super().__init__(**kwargs)
        self._bg_color = bg_color
        self._radius = radius
        with self.canvas.before:
            self._c = Color(*bg_color)
            self._r = RoundedRectangle(pos=self.pos, size=self.size, radius=[radius])
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *_):
        self._r.pos = self.pos
        self._r.size = self.size


class KeyScreen(Screen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref

        root = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(16))
        with root.canvas.before:
            Color(*COLOR_BG)
            self._bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[0])
        root.bind(pos=lambda *_: setattr(self._bg, "pos", root.pos), size=lambda *_: setattr(self._bg, "size", root.size))

        root.add_widget(Label(size_hint_y=0.2))

        card = CardBox(orientation="vertical", padding=dp(20), spacing=dp(12), size_hint_y=None, height=dp(290), bg_color=COLOR_SURFACE)
        card.add_widget(Label(text="AUTO ROULETTE VIP V2", font_size=dp(20), bold=True, color=COLOR_ACCENT, size_hint_y=None, height=dp(32)))
        card.add_widget(Label(text="Digite sua chave de acesso (Key)", font_size=dp(13), color=COLOR_TEXT_DIM, size_hint_y=None, height=dp(24)))

        self.txt_key = TextInput(
            hint_text="Ex: VIP-EMPEROR-2026",
            multiline=False,
            password=True,
            size_hint_y=None,
            height=dp(44),
            background_normal="",
            background_active="",
            background_color=COLOR_SURFACE_ALT,
            foreground_color=COLOR_TEXT,
            hint_text_color=COLOR_TEXT_DIM,
            cursor_color=COLOR_ACCENT,
            padding=[dp(12), dp(10)],
            font_size=dp(15),
        )
        self.txt_key.bind(on_text_validate=self.validar_key)
        card.add_widget(self.txt_key)

        self.lbl_msg = Label(text="", font_size=dp(12), color=COLOR_DANGER, size_hint_y=None, height=dp(22))
        card.add_widget(self.lbl_msg)

        btn_entrar = Button(
            text="DESBLOQUEAR",
            size_hint_y=None,
            height=dp(46),
            background_normal="",
            background_color=COLOR_ACCENT,
            color=COLOR_BLACK_TEXT,
            bold=True,
            font_size=dp(15),
        )
        btn_entrar.bind(on_release=self.validar_key)
        card.add_widget(btn_entrar)

        card.add_widget(Label(text="A chave validada fica salva neste aparelho.", font_size=dp(11), color=COLOR_TEXT_DIM, size_hint_y=None, height=dp(20)))
        root.add_widget(card)
        root.add_widget(Label(size_hint_y=0.35))

        self.add_widget(root)

    def validar_key(self, *_):
        chave = self.txt_key.text.strip()
        if not chave:
            self.lbl_msg.text = "Informe uma chave."
            return
        h = sha256_key(chave)
        if h in ALLOWED_KEY_HASHES:
            self.lbl_msg.text = ""
            self.txt_key.text = ""
            self.app_ref.salvar_licenca(h)
            self.manager.current = "main"
        else:
            self.lbl_msg.text = "Chave invalida. Verifique e tente novamente."


class MainScreen(Screen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.brain = AutoRouletteVipBrainV2()
        self.hist_completo: List[int] = []
        self.sessao_atual: List[int] = []
        self.vizinhos: Dict[int, List[int]] = {int(k): list(v) for k, v in VIZINHOS_MESTRE.items()}
        self.lista_estatica = True
        self.diversificar_roda = True
        self.modo_roda = False
        self.stats = {
            "acertos": 0, "acertos_viz": 0, "total": 0,
            "ia_acertos": 0, "ia_acertos_viz": 0,
            "comb_acertos": 0, "comb_acertos_viz": 0,
        }

        self._build_ui()
        self._carregar_dados()
        self.atualizar_visual()

    def _build_ui(self):
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        with root.canvas.before:
            Color(*COLOR_BG)
            self._bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[0])
        root.bind(pos=lambda *_: setattr(self._bg, "pos", root.pos), size=lambda *_: setattr(self._bg, "size", root.size))

        # Cabeçalho
        hdr = CardBox(orientation="horizontal", padding=[dp(10), dp(6)], spacing=dp(6), size_hint_y=None, height=dp(48))
        hdr.add_widget(Label(text="AUTO VIP V2", bold=True, font_size=dp(15), color=COLOR_ACCENT, halign="left", valign="middle"))
        self.btn_cov = Button(text="COBERT.", size_hint_x=None, width=dp(82), background_normal="", background_color=COLOR_SUCCESS, color=COLOR_BLACK_TEXT, bold=True, font_size=dp(11))
        self.btn_cov.bind(on_release=self.toggle_diversificacao)
        hdr.add_widget(self.btn_cov)
        self.btn_stat = Button(text="ESTATICA", size_hint_x=None, width=dp(84), background_normal="", background_color=COLOR_ACCENT, color=COLOR_BLACK_TEXT, bold=True, font_size=dp(11))
        self.btn_stat.bind(on_release=self.toggle_static_list)
        hdr.add_widget(self.btn_stat)
        root.add_widget(hdr)

        # Histórico visual da sessão
        self.fr_hist = BoxLayout(orientation="horizontal", spacing=dp(4), size_hint_y=None, height=dp(36))
        root.add_widget(self.fr_hist)

        # Painel de estatísticas
        stats_card = CardBox(orientation="vertical", padding=[dp(8), dp(6)], spacing=dp(2), size_hint_y=None, height=dp(96))
        grid_st = GridLayout(cols=3, spacing=dp(2))
        for txt in ["LISTA", "EXATO / HITS", "VIZ +-1 / HITS"]:
            grid_st.add_widget(Label(text=txt, font_size=dp(9), bold=True, color=COLOR_TEXT_DIM))

        grid_st.add_widget(Label(text="VIP", font_size=dp(11), bold=True, color=COLOR_ACCENT))
        self.lbl_vip_ex = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_ACCENT)
        self.lbl_vip_vz = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_INFO)
        grid_st.add_widget(self.lbl_vip_ex)
        grid_st.add_widget(self.lbl_vip_vz)

        grid_st.add_widget(Label(text="IA V2", font_size=dp(11), bold=True, color=COLOR_SUCCESS))
        self.lbl_ia_ex = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_SUCCESS)
        self.lbl_ia_vz = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_INFO)
        grid_st.add_widget(self.lbl_ia_ex)
        grid_st.add_widget(self.lbl_ia_vz)

        grid_st.add_widget(Label(text="COMBIN.", font_size=dp(11), bold=True, color=COLOR_WARNING))
        self.lbl_cb_ex = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_WARNING)
        self.lbl_cb_vz = Label(text="--% (0)", font_size=dp(12), bold=True, color=COLOR_INFO)
        grid_st.add_widget(self.lbl_cb_ex)
        grid_st.add_widget(self.lbl_cb_vz)

        stats_card.add_widget(grid_st)
        self.lbl_footer = Label(text="Base: 0 giros | Ref: 10.8% / 32.4%", font_size=dp(9), color=COLOR_TEXT_DIM, size_hint_y=None, height=dp(16))
        stats_card.add_widget(self.lbl_footer)
        root.add_widget(stats_card)

        # Cartões de sugestão
        sug_row = BoxLayout(orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(76))
        card_ia = CardBox(orientation="vertical", padding=dp(6), spacing=dp(3))
        card_ia.add_widget(Label(text="PREVISAO IA V2", font_size=dp(10), bold=True, color=COLOR_SUCCESS, size_hint_y=None, height=dp(16)))
        self.lbl_cob = Label(text="Cobertura: --/37", font_size=dp(9), color=COLOR_ACCENT, size_hint_y=None, height=dp(14))
        card_ia.add_widget(self.lbl_cob)
        self.fr_sug_ia = BoxLayout(orientation="horizontal", spacing=dp(4))
        card_ia.add_widget(self.fr_sug_ia)

        card_vip = CardBox(orientation="vertical", padding=dp(6), spacing=dp(3))
        card_vip.add_widget(Label(text="LISTA VIP", font_size=dp(10), bold=True, color=COLOR_ACCENT, size_hint_y=None, height=dp(16)))
        self.lbl_vip_hits = Label(text="Hits Totais: 0", font_size=dp(9), color=COLOR_TEXT_DIM, size_hint_y=None, height=dp(14))
        card_vip.add_widget(self.lbl_vip_hits)
        self.fr_sug_vip = BoxLayout(orientation="horizontal", spacing=dp(4))
        card_vip.add_widget(self.fr_sug_vip)

        sug_row.add_widget(card_ia)
        sug_row.add_widget(card_vip)
        root.add_widget(sug_row)

        # Teclado numérico / roda
        self.fr_teclado = GridLayout(cols=7, spacing=dp(3), padding=[0, dp(2)])
        self._montar_teclado()
        root.add_widget(self.fr_teclado)

        # Barra de ferramentas
        tb = CardBox(orientation="horizontal", padding=dp(4), spacing=dp(4), size_hint_y=None, height=dp(46))
        actions = [
            ("Limp", COLOR_DANGER, self.limpar_sessao),
            ("Otim", COLOR_WARNING, self.executar_otimizacao),
            ("Walk", COLOR_SUCCESS, self.recalcular_walk_forward),
            ("List", COLOR_ACCENT, self.ver_lista_atual),
            ("Reset", COLOR_INFO, self.reset_lista_mestra),
            ("Key", COLOR_TEXT_DIM, self.bloquear_app),
        ]
        for txt, cor, fn in actions:
            b = Button(text=txt, background_normal="", background_color=COLOR_SURFACE_ALT, color=cor, bold=True, font_size=dp(11))
            b.bind(on_release=fn)
            tb.add_widget(b)
        root.add_widget(tb)

        self.add_widget(root)

    def _montar_teclado(self):
        self.fr_teclado.clear_widgets()
        ordem = ROLETA_ORDEM if self.modo_roda else list(range(37))
        for n in ordem:
            b = Button(
                text=str(n),
                background_normal="",
                background_color=MAPA_CORES.get(n, COR_PRETO),
                color=(1, 1, 1, 1),
                bold=True,
                font_size=dp(15),
            )
            b.bind(on_release=lambda *_b, num=n: self.registrar_numero(num))
            self.fr_teclado.add_widget(b)

        btn_del = Button(text="DEL", background_normal="", background_color=COLOR_SURFACE_ALT, color=COLOR_TEXT, bold=True, font_size=dp(11))
        btn_del.bind(on_release=self.apagar_ultimo)
        self.fr_teclado.add_widget(btn_del)

        btn_alt = Button(
            text="NUM" if self.modo_roda else "RODA",
            background_normal="",
            background_color=COLOR_ACCENT,
            color=COLOR_BLACK_TEXT,
            bold=True,
            font_size=dp(11),
        )
        btn_alt.bind(on_release=self.alternar_teclado)
        self.fr_teclado.add_widget(btn_alt)

        for _ in range(3):
            self.fr_teclado.add_widget(Label(text=""))

    def alternar_teclado(self, *_):
        self.modo_roda = not self.modo_roda
        self._montar_teclado()

    def toggle_diversificacao(self, *_):
        self.diversificar_roda = not self.diversificar_roda
        if self.diversificar_roda:
            self.btn_cov.text = "COBERT."
            self.btn_cov.background_color = COLOR_SUCCESS
            self.btn_cov.color = COLOR_BLACK_TEXT
        else:
            self.btn_cov.text = "SCORE"
            self.btn_cov.background_color = COLOR_SURFACE_ALT
            self.btn_cov.color = COLOR_SUCCESS
        self.atualizar_visual()

    def toggle_static_list(self, *_):
        self.lista_estatica = not self.lista_estatica
        if self.lista_estatica:
            self.btn_stat.text = "ESTATICA"
            self.btn_stat.background_color = COLOR_ACCENT
            self.btn_stat.color = COLOR_BLACK_TEXT
        else:
            self.btn_stat.text = "DINAMICA"
            self.btn_stat.background_color = COLOR_SURFACE_ALT
            self.btn_stat.color = COLOR_ACCENT

    def get_lista_hibrida(self, num: int, historico: List[int] = None) -> List[int]:
        ref_hist = self.hist_completo if historico is None else historico
        window = ref_hist[-50:]
        h_mestre = 0
        h_fixa = 0
        if len(window) > 10:
            for i in range(len(window) - 1):
                p, n = window[i], window[i + 1]
                if n in self.vizinhos.get(p, []):
                    h_mestre += 1
                if n in VIZINHOS_BASE.get(p, []):
                    h_fixa += 1

        cands_mestre = self.vizinhos.get(num, []) or VIZINHOS_MESTRE.get(num, [])
        cands_fixa = VIZINHOS_BASE.get(num, [])
        scores = defaultdict(float)
        w_m = 1.0 + (h_mestre / 50.0)
        for i, n in enumerate(cands_mestre[:4]):
            scores[n] += (10 / (i + 1)) * w_m
        w_f = 0.8 + (h_fixa / 50.0)
        for i, n in enumerate(cands_fixa[:4]):
            scores[n] += (8 / (i + 1)) * w_f
        for n in set(cands_mestre) & set(cands_fixa):
            scores[n] *= 1.5
        return [b[0] for b in sorted(scores.items(), key=lambda x: x[1], reverse=True)[:4]]

    def registrar_numero(self, n: int):
        self._atualizar_stats(n)
        if self.hist_completo and not self.lista_estatica:
            prev = self.hist_completo[-1]
            if n not in self.vizinhos.get(prev, []):
                sugestoes = self.brain.prever(prev, diversificar_roda=self.diversificar_roda)
                for num_sug, _ in sugestoes[:2]:
                    if num_sug == n:
                        self.vizinhos.setdefault(prev, [])
                        if n not in self.vizinhos[prev]:
                            self.vizinhos[prev].append(n)
                            if len(self.vizinhos[prev]) > 4:
                                self.vizinhos[prev].pop(0)
        self.hist_completo.append(n)
        self.sessao_atual.append(n)
        self.brain.registrar(n)
        self.atualizar_visual()
        self._salvar_dados()

    def _atualizar_stats(self, n: int):
        if not self.hist_completo:
            return
        prev = self.hist_completo[-1]
        self.stats["total"] += 1
        prev_m = self.get_lista_hibrida(prev)
        if n in prev_m:
            self.stats["acertos"] += 1
            self.stats["acertos_viz"] += 1
        elif any(n in VIZINHOS_RODA_1[a] for a in prev_m):
            self.stats["acertos_viz"] += 1

        ia_raw = self.brain.prever(prev, vizinhos_fixos=prev_m, usar_bonus_mestre=False, diversificar_roda=self.diversificar_roda)
        prev_ia = [p[0] for p in ia_raw[:4]]
        ia_ex = n in prev_ia
        ia_vz = ia_ex or any(n in VIZINHOS_RODA_1[a] for a in prev_ia)
        if ia_ex:
            self.stats["ia_acertos"] += 1
        if ia_vz:
            self.stats["ia_acertos_viz"] += 1

        cb_ex = (n in prev_m) or ia_ex
        cb_vz = cb_ex or any(n in VIZINHOS_RODA_1[a] for a in (set(prev_m) | set(prev_ia)))
        if cb_ex:
            self.stats["comb_acertos"] += 1
        if cb_vz:
            self.stats["comb_acertos_viz"] += 1

    def _recalcular_stats_total(self):
        self.stats = {k: 0 for k in self.stats}
        if len(self.hist_completo) < 2:
            return
        hist = self.hist_completo[-1000:]
        temp = AutoRouletteVipBrainV2(alpha=self.brain.alpha, janela_momentum=self.brain.janela_momentum, janela_ciclo=self.brain.janela_ciclo)
        temp.registrar(hist[0])
        for i in range(1, len(hist)):
            prev, n = hist[i - 1], hist[i]
            self.stats["total"] += 1
            pm = self.get_lista_hibrida(prev, historico=hist[:i])
            pi = [p[0] for p in temp.prever(prev, diversificar_roda=self.diversificar_roda)[:4]]
            hm = n in pm
            hi = n in pi
            if hm:
                self.stats["acertos"] += 1
                self.stats["acertos_viz"] += 1
            elif any(n in VIZINHOS_RODA_1[a] for a in pm):
                self.stats["acertos_viz"] += 1
            if hi:
                self.stats["ia_acertos"] += 1
                self.stats["ia_acertos_viz"] += 1
            elif any(n in VIZINHOS_RODA_1[a] for a in pi):
                self.stats["ia_acertos_viz"] += 1
            if hm or hi:
                self.stats["comb_acertos"] += 1
                self.stats["comb_acertos_viz"] += 1
            elif any(n in VIZINHOS_RODA_1[a] for a in (set(pm) | set(pi))):
                self.stats["comb_acertos_viz"] += 1
            temp.registrar(n)

    def recalcular_walk_forward(self, *_):
        self._recalcular_stats_total()
        self.atualizar_visual()

    def apagar_ultimo(self, *_):
        if self.hist_completo:
            self.hist_completo.pop()
            self.brain.reconstruir(self.hist_completo)
        if self.sessao_atual:
            self.sessao_atual.pop()
        self._recalcular_stats_total()
        self.atualizar_visual()
        self._salvar_dados()

    def limpar_sessao(self, *_):
        self.sessao_atual = []
        self.stats = {k: 0 for k in self.stats}
        self.atualizar_visual()

    def reset_lista_mestra(self, *_):
        self.vizinhos = {int(k): list(v) for k, v in VIZINHOS_MESTRE.items()}
        self._recalcular_stats_total()
        self.atualizar_visual()
        self._salvar_dados()
        self._popup_info("Reset", "Lista VIP restaurada para o padrao Mestre.")

    def executar_otimizacao(self, *_):
        if len(self.hist_completo) < 30:
            self._popup_info("Aviso", "Registre pelo menos 30 giros para otimizar.")
            return
        threading.Thread(target=self._otimizacao_thread, daemon=True).start()

    def _otimizacao_thread(self):
        hist = list(self.hist_completo)
        threshold_min = max(2, 2 + (len(hist) // 1000))
        transicoes = defaultdict(list)
        for i in range(len(hist) - 1):
            transicoes[hist[i]].append(hist[i + 1])

        novos_v = {}
        for n in range(37):
            cand = Counter(transicoes[n])
            pool = {num for num, hits in cand.items() if hits >= threshold_min}
            pool.update([num for num, _ in self.brain.prever(n, diversificar_roda=self.diversificar_roda)[:2]])
            pool = list(pool)
            if not pool:
                novos_v[n] = self.vizinhos.get(n, [])[:4]
                continue
            hist_subset = transicoes[n]
            target_size = min(len(pool), 4)
            melhor_combo = []
            max_hits = -1
            for combo in combinations(pool, target_size):
                cob = set()
                for p in combo:
                    cob.update(COBERTURA_RODA_1[int(p)])
                hits = sum(1 for nxt in hist_subset if nxt in cob)
                if hits > max_hits:
                    max_hits = hits
                    melhor_combo = list(combo)
            novos_v[n] = [int(x) for x in melhor_combo]

        self.vizinhos = {int(k): v for k, v in novos_v.items()}
        self._salvar_dados()
        Clock.schedule_once(lambda *_: (self.atualizar_visual(), self._popup_info("Otimizacao", "Lista VIP V2 otimizada com sucesso!")))

    def ver_lista_atual(self, *_):
        texto = "\n".join(f"Num {k:2d}: {', '.join(map(str, self.vizinhos.get(k, [])[:4]))}" for k in range(37))
        sv = ScrollView()
        lbl = Label(text=texto, size_hint_y=None, halign="left", valign="top", color=COLOR_TEXT, font_size=dp(13))
        lbl.bind(texture_size=lambda *_: setattr(lbl, "height", lbl.texture_size[1]))
        lbl.bind(width=lambda *_: setattr(lbl, "text_size", (lbl.width - dp(12), None)))
        sv.add_widget(lbl)
        Popup(title="Lista VIP V2", content=sv, size_hint=(0.86, 0.8)).open()

    def bloquear_app(self, *_):
        self.app_ref.remover_licenca()
        self.manager.current = "key"

    def _popup_info(self, title: str, msg: str):
        Popup(title=title, content=Label(text=msg, color=COLOR_TEXT), size_hint=(0.82, 0.28)).open()

    def _badge(self, text: str, bg, fg):
        lbl = Label(text=text, bold=True, color=fg, font_size=dp(13))
        with lbl.canvas.before:
            c = Color(*bg)
            r = RoundedRectangle(pos=lbl.pos, size=lbl.size, radius=[dp(6)])
        lbl.bind(pos=lambda *_: setattr(r, "pos", lbl.pos), size=lambda *_: setattr(r, "size", lbl.size))
        return lbl

    def atualizar_visual(self):
        # Histórico
        self.fr_hist.clear_widgets()
        for n in reversed(self.sessao_atual[-8:]):
            self.fr_hist.add_widget(self._badge(str(n), MAPA_CORES.get(n, COR_PRETO), (1, 1, 1, 1)))
        if not self.sessao_atual:
            self.fr_hist.add_widget(Label(text="Aguardando giros...", color=COLOR_TEXT_DIM, font_size=dp(11)))

        # Estatísticas
        t = self.stats["total"]
        if t > 0:
            self.lbl_vip_ex.text = f"{(self.stats['acertos'] / t) * 100:.1f}% ({self.stats['acertos']})"
            self.lbl_vip_vz.text = f"{(self.stats['acertos_viz'] / t) * 100:.1f}% ({self.stats['acertos_viz']})"
            self.lbl_ia_ex.text = f"{(self.stats['ia_acertos'] / t) * 100:.1f}% ({self.stats['ia_acertos']})"
            self.lbl_ia_vz.text = f"{(self.stats['ia_acertos_viz'] / t) * 100:.1f}% ({self.stats['ia_acertos_viz']})"
            self.lbl_cb_ex.text = f"{(self.stats['comb_acertos'] / t) * 100:.1f}% ({self.stats['comb_acertos']})"
            self.lbl_cb_vz.text = f"{(self.stats['comb_acertos_viz'] / t) * 100:.1f}% ({self.stats['comb_acertos_viz']})"
            self.lbl_footer.text = f"Base: {len(self.hist_completo)} giros | Aval: {t} | Ref: 10.8% / 32.4%"
        else:
            for lbl in (self.lbl_vip_ex, self.lbl_vip_vz, self.lbl_ia_ex, self.lbl_ia_vz, self.lbl_cb_ex, self.lbl_cb_vz):
                lbl.text = "--% (0)"
            self.lbl_footer.text = f"Base: {len(self.hist_completo)} giros | Ref: 10.8% / 32.4%"

        # Sugestões
        self.fr_sug_ia.clear_widgets()
        self.fr_sug_vip.clear_widgets()
        if not self.hist_completo:
            self.lbl_cob.text = "Cobertura: --/37"
            self.lbl_vip_hits.text = "Hits Totais: 0"
            self.fr_sug_ia.add_widget(Label(text="---", color=COLOR_TEXT_DIM))
            self.fr_sug_vip.add_widget(Label(text="---", color=COLOR_TEXT_DIM))
            return

        ultimo = self.hist_completo[-1]
        viz_m = self.get_lista_hibrida(ultimo)
        prev_ia = self.brain.prever(ultimo, diversificar_roda=self.diversificar_roda)
        nums_ia = [p[0] for p in prev_ia[:4]]
        coinc = set(nums_ia) & set(viz_m[:4])

        cob = len(set().union(*(COBERTURA_RODA_1[n] for n in nums_ia))) if nums_ia else 0
        self.lbl_cob.text = f"Cobertura: {cob}/37 casas"

        cores_rank = [COLOR_ACCENT, hex_rgba("#C0C0C0"), hex_rgba("#CD7F32"), COLOR_INFO]
        for i, n in enumerate(nums_ia):
            fg = COLOR_BLACK_TEXT if i < 3 else (1, 1, 1, 1)
            self.fr_sug_ia.add_widget(self._badge(str(n), cores_rank[i], fg))

        hits_lista = sum(
            1 for i in range(1, len(self.hist_completo))
            if self.hist_completo[i - 1] == ultimo and self.hist_completo[i] in viz_m
        ) if len(self.hist_completo) > 1 else 0
        self.lbl_vip_hits.text = f"Hits Totais: {hits_lista}"
        for n in viz_m[:4]:
            bg = COLOR_ACCENT if n in coinc else COLOR_SURFACE_ALT
            fg = COLOR_BLACK_TEXT if n in coinc else (1, 1, 1, 1)
            self.fr_sug_vip.add_widget(self._badge(str(n), bg, fg))

    def _profile_path(self) -> str:
        return os.path.join(self.app_ref.user_data_dir, "auto_roulette_vip_v2.json")

    def _carregar_dados(self):
        path = self._profile_path()
        if not os.path.exists(path):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.hist_completo = list(data.get("hist", []))
            if data.get("vizinhos"):
                self.vizinhos = {int(k): list(v) for k, v in data["vizinhos"].items()}
            brain_data = data.get("brain", {})
            if brain_data.get("version") == 2:
                self.brain.importar(brain_data)
            elif self.hist_completo:
                self.brain.reconstruir(self.hist_completo)
        except Exception:
            pass

    def _salvar_dados(self):
        path = self._profile_path()
        data = {
            "nome": "Auto_Roulette_Vip_V2_Android",
            "hist": self.hist_completo[-5000:],
            "vizinhos": {str(k): list(v) for k, v in self.vizinhos.items()},
            "brain": self.brain.exportar(),
        }

        def bg():
            try:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f)
            except OSError:
                pass

        threading.Thread(target=bg, daemon=True).start()


class AutoRouletteVipAndroidApp(App):
    def build(self):
        self.title = "Auto Roulette VIP V2"
        Window.clearcolor = COLOR_BG
        sm = ScreenManager()
        sm.add_widget(KeyScreen(self, name="key"))
        sm.add_widget(MainScreen(self, name="main"))
        sm.current = "main" if self._licenca_valida() else "key"
        return sm

    def _license_path(self) -> str:
        return os.path.join(self.user_data_dir, "license.json")

    def _licenca_valida(self) -> bool:
        path = self._license_path()
        if not os.path.exists(path):
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("key_hash") in ALLOWED_KEY_HASHES
        except Exception:
            return False

    def salvar_licenca(self, key_hash: str):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self._license_path(), "w", encoding="utf-8") as f:
                json.dump({"key_hash": key_hash}, f)
        except OSError:
            pass

    def remover_licenca(self):
        path = self._license_path()
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


if __name__ == "__main__":
    AutoRouletteVipAndroidApp().run()
