# 🛗 Controle em Nuvem para Elevador Pantográfico

Sistema híbrido de acionamento e monitoramento para elevador pantográfico, integrando operação remota via aplicativo **Android**, controle local em **Python** e sincronização em tempo real através do **Firebase**.

---

## ⚙️ Funcionamento do Sistema

A arquitetura do projeto opera de forma híbrida, garantindo flexibilidade tanto para operação à distância quanto para controle direto junto ao equipamento:

- **Controle Remoto (Android):** Aplicativo mobile que envia comandos de operação (subida, descida e parada) e acompanha o estado atual do elevador pela nuvem.
- **Controle Local (Python):** Aplicação executada localmente junto ao sistema de atuação, responsável por sincronizar os comandos recebidos do Firebase com o hardware e permitir a operação local.
- **Comunicação em Nuvem (Firebase):** Ponte de comunicação em tempo real entre o aplicativo Android e o módulo Python, mantendo os estados e comandos atualizados instantaneamente.

---

## 📸 Imagens do Projeto

### Aplicativo Android (Controle Remoto)
![Tela do Aplicativo Android]<img width="1080" height="2408" alt="1000081312" src="https://github.com/user-attachments/assets/f0ec6b64-28dd-405a-ab86-7e7997dfad02" />


### Interface / Sistema Local (Python)
![Sistema Local Python]<img width="960" height="504" alt="image" src="https://github.com/user-attachments/assets/c291a4fd-a15f-4dfe-b581-bfa439cbfaba" />


---

## 📁 Estrutura do Repositório

```text
├── android/        # Código-fonte do aplicativo mobile Android
├── assets/         # Imagens e capturas de tela do projeto
├── python/         # Scripts de controle local e integração com Firebase/hardware
└── README.md       # Documentação do projeto
```

---

## 🚀 Como Configurar e Executar

### 1. Clonar o repositório
```bash
git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)
cd seu-repositorio
```

### 2. Configurar o Firebase
1. Crie um projeto no [Console do Firebase](https://console.firebase.google.com/) e ative o **Realtime Database** (ou Firestore, conforme sua implementação).
2. **No Android:** Baixe o arquivo `google-services.json` e adicione-o na pasta `app/` do projeto Android.
3. **No Python:** Gere a chave privada da conta de serviço (`.json`) nas configurações do projeto no Firebase e salve-a no diretório correspondente da aplicação Python.

### 3. Executar a aplicação Python
```bash
cd python
pip install firebase-admin
python main.py
```
*(Ajuste o nome do arquivo principal e as dependências conforme os arquivos da sua pasta `python/`.)*

### 4. Executar o aplicativo Android
1. Abra a pasta `android/` no **Android Studio**.
2. Aguarde a sincronização do Gradle.
3. Compile e execute em um dispositivo físico ou emulador.

---

## 🔒 Aviso de Segurança (Firebase)

> **Atenção:** Nunca envie chaves privadas ou arquivos de credenciais sensíveis (como `serviceAccountKey.json` ou chaves de API restritas) para repositórios públicos no GitHub.
> * Adicione esses arquivos ao seu `.gitignore`.
> * Configure as **Regras de Segurança (Security Rules)** no Firebase para evitar acessos não autorizados ao banco de dados.

---

## 👨‍💻 Autor

Desenvolvido por **Gabriel Rubbo**
