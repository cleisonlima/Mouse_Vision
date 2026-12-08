# Controle de Mouse por Visão

Projeto em Python que usa a câmera para controlar o computador:

- movimento do mouse: nariz;
- clique esquerdo: piscar com o olho esquerdo;
- clique direito: piscar com o olho direito;
- arrastar: manter a boca aberta;
- pausa/retomada: tecla `F`;
- recalibrar: tecla `G`;
- sair: tecla `Esc`.

## Instalação

No terminal do VS Code:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Caso o PowerShell bloqueie a ativação da venv:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Aviso

Mantenha iluminação uniforme, posicione o rosto centralizado e permita acesso à câmera no Windows. Ajustes como sensibilidade e limiar dos olhos ficam no início de `main.py`.

## Se a câmera ficar preta

1. Abra **Configurações do Windows > Privacidade e segurança > Câmera**.
2. Ative **Acesso à câmera** e **Permitir que aplicativos da área de trabalho acessem a câmera**.
3. Feche outros aplicativos que estejam usando a webcam (Teams, Zoom, navegador etc.).
4. Execute `python test_camera.py` e confira a imagem `camera_test.jpg`.
