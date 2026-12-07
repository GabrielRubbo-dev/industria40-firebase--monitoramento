import tkinter as tk
from tkinter import ttk, messagebox
import serial
import requests
import threading
import time

# ==========================================
# CONFIGURAÇÃO DA PORTA COM, FIREBASE E VARIÁVEIS
# ==========================================
PORTA_COM = "COM11"
FIREBASE_BASE = "https://controleelevadornxt-default-rtdb.firebaseio.com"
FIREBASE_URL_RAIZ = f"{FIREBASE_BASE}/.json"
FIREBASE_URL = f"{FIREBASE_BASE}/status_conexao.json"
FIREBASE_URL_COMANDO = f"{FIREBASE_BASE}/comando_remoto.json"
FIREBASE_URL_POTENCIA = f"{FIREBASE_BASE}/potencia_motor.json"
FIREBASE_URL_MODO = f"{FIREBASE_BASE}/modo_operacao.json"

nxt_serial = None
tecla_pressionada = None
ultimo_comando_remoto = "parar"
ultima_potencia = 60
ultimo_modo = "manual"

janela = None
lbl_status = None
btn_conectar = None
btn_desconectar = None
var_modo = None
slider_velocidade = None
lbl_valor_vel = None

# ==========================================
# INTEGRAÇÃO COM FIREBASE
# ==========================================
def enviar_status_firebase(status_texto, is_conectado):
    def tarefa():
        try:
            dados = {"status": status_texto, "conectado": is_conectado}
            requests.put(FIREBASE_URL, json=dados, timeout=3)
        except Exception as e:
            print(f"Aviso: Erro ao atualizar o Firebase - {e}")
    threading.Thread(target=tarefa, daemon=True).start()

def sincronizar_modo_pc():
    global ultimo_modo
    novo_modo = var_modo.get()
    if novo_modo != ultimo_modo:
        ultimo_modo = novo_modo
        def tarefa():
            try:
                requests.put(FIREBASE_URL_MODO, json=novo_modo, timeout=3)
            except Exception as e:
                print(f"Aviso: Erro ao sincronizar modo - {e}")
        threading.Thread(target=tarefa, daemon=True).start()

def escutar_comandos_firebase():
    global ultimo_comando_remoto, ultima_potencia, ultimo_modo
    sessao = requests.Session()  # Reutiliza conexão HTTPS (muito mais rápido)

    while True:
        try:
            # Faz 1 única leitura para pegar modo, potência e comando de uma vez
            resposta = sessao.get(FIREBASE_URL_RAIZ, timeout=3)
            if resposta.status_code == 200:
                dados = resposta.json() or {}

                # 1. Atualiza Potência primeiro
                potencia = dados.get("potencia_motor")
                if potencia is not None and potencia != ultima_potencia:
                    ultima_potencia = potencia
                    janela.after(0, lambda p=potencia: slider_velocidade.set(p))

                # 2. Atualiza Modo de Operação ANTES de executar o comando
                modo = dados.get("modo_operacao")
                if modo and modo != ultimo_modo:
                    ultimo_modo = modo
                    janela.after(0, lambda m=modo: var_modo.set(m))

                # 3. Processa o Comando
                comando = dados.get("comando_remoto")
                if comando and comando != ultimo_comando_remoto:
                    print(f"📡 Comando: '{comando}' (modo: {ultimo_modo})")
                    ultimo_comando_remoto = comando

                    if comando == "subir":
                        janela.after(0, acionar_subida_inicio)
                        if ultimo_modo == "auto":
                            ultimo_comando_remoto = "livre"
                            sessao.put(FIREBASE_URL_COMANDO, json="livre", timeout=3)

                    elif comando == "descer":
                        janela.after(0, acionar_descida_inicio)
                        if ultimo_modo == "auto":
                            ultimo_comando_remoto = "livre"
                            sessao.put(FIREBASE_URL_COMANDO, json="livre", timeout=3)

                    elif comando == "parar":
                        janela.after(0, parar_remoto)

                    elif comando == "emergencia":
                        janela.after(0, parar_elevador)
                        ultimo_comando_remoto = "livre"
                        sessao.put(FIREBASE_URL_COMANDO, json="livre", timeout=3)

                    elif comando == "conectar":
                        janela.after(0, conectar_nxt)
                        ultimo_comando_remoto = "livre"
                        sessao.put(FIREBASE_URL_COMANDO, json="livre", timeout=3)

                    elif comando == "desconectar":
                        janela.after(0, desconectar_nxt)
                        ultimo_comando_remoto = "livre"
                        sessao.put(FIREBASE_URL_COMANDO, json="livre", timeout=3)

        except Exception as e:
            print(f"⚠️ Erro de leitura do Firebase: {e}")

        time.sleep(0.15)

# ==========================================
# FUNÇÕES DE COMANDO DO MOTOR
# ==========================================
def obter_byte_velocidade(potencia_pct):
    val = int(potencia_pct)
    byte_subir = bytes([val])
    val_negativo = (256 - val) & 0xFF
    byte_descer = bytes([val_negativo])
    return byte_subir, byte_descer

def enviar_comando_motor(potencia_byte, limite_graus=0):
    if nxt_serial and nxt_serial.is_open:
        tacho_bytes = limite_graus.to_bytes(4, byteorder='little')
        comando = b'\x0c\x00\x80\x04\x00' + potencia_byte + b'\x01\x01\x00\x20' + tacho_bytes
        nxt_serial.write(comando)

def parar_elevador():
    global tecla_pressionada
    tecla_pressionada = None  # Destrava sempre para o próximo acionamento funcionar
    if nxt_serial and nxt_serial.is_open:
        comando_parar = b'\x0c\x00\x80\x04\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00'
        nxt_serial.write(comando_parar)

def parar_remoto():
    global tecla_pressionada
    tecla_pressionada = None
    if var_modo.get() == "manual":
        parar_elevador()

def subir_elevador():
    val_subir, _ = obter_byte_velocidade(slider_velocidade.get())
    # DICA: Se quiser limitar a subida no modo manual a meio giro igual à descida,
    # troque a linha abaixo por: graus = 180
    graus = 180 if var_modo.get() == "auto" else 0
    enviar_comando_motor(val_subir, graus)

def descer_elevador():
    _, val_descer = obter_byte_velocidade(slider_velocidade.get())
    graus = 180
    enviar_comando_motor(val_descer, graus)

# ==========================================
# FUNÇÕES DE COMUNICAÇÃO SERIAL
# ==========================================
def conectar_nxt():
    global nxt_serial
    if nxt_serial and nxt_serial.is_open: return
    lbl_status.config(text=f"A Ligar na {PORTA_COM}...", fg="#F39C12")
    janela.update()
    try:
        nxt_serial = serial.Serial(PORTA_COM, 9600, timeout=2)
        lbl_status.config(text="● LIGADO! Elevador Pronto", fg="#27AE60")
        janela.focus_set()
        btn_conectar.config(state=tk.DISABLED, bg="#BDC3C7")
        btn_desconectar.config(state=tk.NORMAL, bg="#E74C3C")
        enviar_status_firebase("LIGADO", True)
    except Exception as e:
        lbl_status.config(text="● ERRO de Ligação", fg="#C0392B")
        btn_conectar.config(state=tk.NORMAL, bg="#3498DB")
        btn_desconectar.config(state=tk.DISABLED, bg="#BDC3C7")
        messagebox.showerror("Erro", f"Detalhes: {e}")

def desconectar_nxt():
    global nxt_serial
    if nxt_serial and nxt_serial.is_open:
        try:
            parar_elevador()
            nxt_serial.close()
        except: pass
    nxt_serial = None
    lbl_status.config(text="● DESCONECTADO (Sem ligação)", fg="gray")
    btn_conectar.config(state=tk.NORMAL, bg="#3498DB")
    btn_desconectar.config(state=tk.DISABLED, bg="#BDC3C7")
    enviar_status_firebase("DESCONECTADO", False)

# ==========================================
# LÓGICA MANUAL vs AUTOMÁTICO
# ==========================================
def acionar_subida_inicio(event=None):
    global tecla_pressionada
    if not (nxt_serial and nxt_serial.is_open): return
    if var_modo.get() == "manual":
        if tecla_pressionada == 'w': return
        tecla_pressionada = 'w'
        subir_elevador()
    else:
        subir_elevador()

def acionar_subida_fim(event=None):
    global tecla_pressionada
    if not (nxt_serial and nxt_serial.is_open): return
    if var_modo.get() == "manual":
        tecla_pressionada = None
        parar_elevador()

def acionar_descida_inicio(event=None):
    global tecla_pressionada
    if not (nxt_serial and nxt_serial.is_open): return
    if var_modo.get() == "manual":
        if tecla_pressionada == 's': return
        tecla_pressionada = 's'
        descer_elevador()
    else:
        descer_elevador()

def acionar_descida_fim(event=None):
    global tecla_pressionada
    if not (nxt_serial and nxt_serial.is_open): return
    if var_modo.get() == "manual":
        tecla_pressionada = None
        parar_elevador()

def ao_pressionar_tecla(event):
    if not (nxt_serial and nxt_serial.is_open): return
    tecla = event.char.lower()
    if tecla == 'w': acionar_subida_inicio()
    elif tecla == 's': acionar_descida_inicio()

def ao_soltar_tecla(event):
    if not (nxt_serial and nxt_serial.is_open): return
    tecla = event.char.lower()
    if tecla == 'w': acionar_subida_fim()
    elif tecla == 's': acionar_descida_fim()

def fechar_app():
    desconectar_nxt()
    janela.destroy()

def atualizar_label_velocidade(val):
    pct = int(float(val))
    lbl_valor_vel.config(text=f"{pct}%")

# ==========================================
# INTERFACE GRÁFICA (TKINTER)
# ==========================================
bg_color, card_color, text_color = "#F0F2F5", "#FFFFFF", "#2C3E50"
btn_conn_color, btn_disc_color = "#3498DB", "#BDC3C7"
btn_up_color, btn_down_color, btn_stop_color = "#27AE60", "#2980B9", "#C0392B"

janela = tk.Tk()
janela.title("Painel de Controlo NXT")
janela.geometry("420x680")
janela.configure(bg=bg_color)
janela.protocol("WM_DELETE_WINDOW", fechar_app)

lbl_titulo = tk.Label(janela, text="Controle do Elevador NXT", font=("Segoe UI", 18, "bold"), fg=text_color, bg=bg_color)
lbl_titulo.pack(pady=(20, 10))

frame_conn = tk.LabelFrame(janela, text=" Conexão Bluetooth ", font=("Segoe UI", 11, "bold"), fg=text_color, bg=card_color, padx=15, pady=10, bd=1, relief="ridge")
frame_conn.pack(pady=10, fill="x", padx=25)

frame_botoes_conn = tk.Frame(frame_conn, bg=card_color)
frame_botoes_conn.pack(pady=5)
btn_conectar = tk.Button(frame_botoes_conn, text="Ligar", command=conectar_nxt, font=("Segoe UI", 10, "bold"), bg=btn_conn_color, fg="white", relief="flat", padx=20, pady=6)
btn_conectar.pack(side="left", padx=10)
btn_desconectar = tk.Button(frame_botoes_conn, text="Desligar", command=desconectar_nxt, font=("Segoe UI", 10, "bold"), bg=btn_disc_color, fg="white", relief="flat", padx=20, pady=6, state=tk.DISABLED)
btn_desconectar.pack(side="left", padx=10)
lbl_status = tk.Label(frame_conn, text="● DESCONECTADO (Sem ligação)", font=("Segoe UI", 10, "bold"), fg="#7F8C8D", bg=card_color)
lbl_status.pack(pady=(10, 0))

frame_modo = tk.LabelFrame(janela, text=" Modo de Operação ", font=("Segoe UI", 11, "bold"), fg=text_color, bg=card_color, padx=15, pady=10, bd=1, relief="ridge")
frame_modo.pack(pady=10, fill="x", padx=25)
var_modo = tk.StringVar(value="manual")
tk.Radiobutton(frame_modo, text="Manual (Segurar botão ou Tecla 'W'/'S')", variable=var_modo, value="manual", command=sincronizar_modo_pc, font=("Segoe UI", 10), fg=text_color, bg=card_color, highlightthickness=0).pack(anchor="w", pady=3)
tk.Radiobutton(frame_modo, text="Automático (Clique para meio giro)", variable=var_modo, value="auto", command=sincronizar_modo_pc, font=("Segoe UI", 10), fg=text_color, bg=card_color, highlightthickness=0).pack(anchor="w", pady=3)

frame_vel = tk.LabelFrame(janela, text=" Potência do Motor ", font=("Segoe UI", 11, "bold"), fg=text_color, bg=card_color, padx=15, pady=10, bd=1, relief="ridge")
frame_vel.pack(pady=10, fill="x", padx=25)
frame_slider_inner = tk.Frame(frame_vel, bg=card_color)
frame_slider_inner.pack(fill="x")
slider_velocidade = ttk.Scale(frame_slider_inner, from_=20, to=100, orient="horizontal", length=250, command=atualizar_label_velocidade)
slider_velocidade.set(60)
slider_velocidade.pack(side="left", padx=(0, 10))
lbl_valor_vel = tk.Label(frame_slider_inner, text="60%", font=("Segoe UI", 14, "bold"), fg=btn_conn_color, bg=card_color)
lbl_valor_vel.pack(side="right", padx=(10, 0))

frame_botoes = tk.Frame(janela, bg=bg_color)
frame_botoes.pack(pady=15, padx=25)
btn_subir = tk.Button(frame_botoes, text="▲ SUBIR", font=("Segoe UI", 13, "bold"), bg=btn_up_color, fg="white", width=14, height=2, relief="flat")
btn_subir.pack(side="left", padx=8)
btn_subir.bind("<ButtonPress-1>", acionar_subida_inicio)
btn_subir.bind("<ButtonRelease-1>", acionar_subida_fim)

btn_descer = tk.Button(frame_botoes, text="▼ DESCER", font=("Segoe UI", 13, "bold"), bg=btn_down_color, fg="white", width=14, height=2, relief="flat")
btn_descer.pack(side="left", padx=8)
btn_descer.bind("<ButtonPress-1>", acionar_descida_inicio)
btn_descer.bind("<ButtonRelease-1>", acionar_descida_fim)

tk.Button(janela, text="⏹ PARAR EMERGÊNCIA", command=parar_elevador, font=("Segoe UI", 12, "bold"), bg=btn_stop_color, fg="white", relief="flat", width=34, height=2).pack(pady=(5, 20))

janela.bind("<KeyPress>", ao_pressionar_tecla)
janela.bind("<KeyRelease>", ao_soltar_tecla)

enviar_status_firebase("DESCONECTADO", False)
requests.put(FIREBASE_URL_COMANDO, json="parar")
requests.put(FIREBASE_URL_POTENCIA, json=60)
requests.put(FIREBASE_URL_MODO, json="manual")

threading.Thread(target=escutar_comandos_firebase, daemon=True).start()
janela.mainloop()