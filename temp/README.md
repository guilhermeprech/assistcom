# AssistCom - Reconhecimento de Gestos

Primeira implementação do reconhecimento de gestos do projeto AssistCom.

Atualmente a funcionalidade utiliza a webcam para detectar a mão do usuário e
reconhecer dois gestos:

- Mão aberta
- Punho fechado

O reconhecimento é realizado utilizando OpenCV e MediaPipe.

## Requisitos

- Python 3.12
- Webcam

## Instalação

### Windows

Criar o ambiente virtual:

```powershell
py -3.12 -m venv .venv