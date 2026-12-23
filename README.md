# LubriScan

App de lubrificação da PB1 (nome provisório).

App web (funciona offline) com as informações de lubrificação dos equipamentos, acessado pelos QR codes instalados na área.

Endereço: https://brensoliveira12.github.io/Lubrificacao/

Os dados são gerados a partir da planilha de conferência (somente linhas com status "Conferido").

## Como atualizar o app

1. Abra a pasta [`dados`](dados) e clique em **Add file → Upload files**.
2. Arraste a planilha de conferência (.xlsx) e clique em **Commit changes**.
3. Acompanhe na aba **Actions**. Em 1 a 2 minutos o app está atualizado.

Só quem tem permissão de escrita no repositório consegue enviar a planilha.
O gerador fica em `tools/` (`build_app.py` + `template.html`).
