# 🛗 Controle de Elevador NXT

Este projeto é uma aplicação desktop com interface gráfica para controlar um protótipo de elevador construído com hardware LEGO NXT. O sistema permite ao usuário operar o motor pelo computador ou remotamente, ajustando a potência e alternando entre os modos de operação manual e automático. ⚙️

## 📱 O Aplicativo e a Integração na Nuvem ☁️
Para expandir o controle do sistema, o projeto conta com um aplicativo mobile que funciona como o painel de um elevador real. 

A comunicação entre o aplicativo e o motor ocorre de forma contínua através da internet, utilizando o **Firebase Realtime Database**. Quando o usuário aciona um botão no app, a requisição é enviada para a nuvem. O programa em Python, que roda no computador, detecta essa atualização em tempo real e repassa o comando físico para o elevador através da conexão Bluetooth. 🔄

# Demonstração Visual
* App:
<img width="717" height="1600" alt="33bf658a-2ea3-4210-83ef-e24c5d0aecf8" src="https://github.com/user-attachments/assets/e95c6c06-d411-40c5-bd93-6341fa7779c8" />
<img width="717" height="1600" alt="93c39896-e658-46fc-b465-2d34d19a39c0" src="https://github.com/user-attachments/assets/a190b41a-d431-4372-88ed-f4072a787c97" />

* Python:
<img width="956" height="499" alt="image" src="https://github.com/user-attachments/assets/9817e358-dace-41b6-a196-d1ca497027e9" />

## 🛠️ Linguagens, Plataformas e Ferramentas
* 🐍 **Linguagem Principal:** Python.
* 🖼️ **Interface Gráfica:** Tkinter (ferramenta nativa do Python para criação de telas e botões).
* 📻 **Comunicação de Hardware:** PySerial (biblioteca utilizada para enviar os comandos via porta Bluetooth).
* 🔥 **Integração Web:** Firebase (banco de dados na nuvem) e a biblioteca `requests`.
* ⏱️ **Gerenciamento de Processos:** Biblioteca `threading` (usada para executar múltiplas tarefas ao mesmo tempo).

## 💡 O Maior Desafio e Como Foi Resolvido
Durante o desenvolvimento, o maior desafio foi fazer com que o programa gerenciasse a conexão Bluetooth com o elevador e a recepção de dados da dados. 🧩

Para resolver esse problema utilizei o Gemini como forma de auxilio/apoio. Dessa forma, consegui fazer a aplicação escutar a nuvem de forma invisível, deixando a interface principal totalmente livre e responsiva para o usuário. 🚀

## 📖 Instruções Básicas

Para clonar e executar este projeto na sua máquina, siga os passos abaixo:

1. **Clone o repositório:** 📂
   Abra o seu terminal (Prompt de Comando ou Git Bash) e digite:
   ```bash
   git clone [https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git](https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git)
