# VK Metrics Wrapped

Crie um vídeo vertical de até 90 segundos com os resultados da sua organização.

**[Baixar a skill em ZIP](https://github.com/marceloatavora/vk-wrapped/releases/latest/download/vk-wrapped.zip)**

O download é público. Você não precisa vincular sua conta do GitHub nem conceder acesso a repositórios. Use o ZIP do link acima, sem descompactar. O botão Code baixa o projeto inteiro.

## Claude

1. Abra [Plugins](https://claude.ai/plugins) e escolha **Adicionar → Fazer upload de plugin**.
2. Selecione o ZIP e confirme. Ative a execução de código e criação de arquivos.
3. Conecte o MCP do VK Metrics com sua própria conta. Em uma conversa nova, use o pedido abaixo.

## ChatGPT

Se sua conta tiver **Plugins → Habilidades**, escolha **Adicionar habilidade → Carregar do seu computador**. Selecione o ZIP. Conecte o VK Metrics na mesma conta.

## Pedido de exemplo

> Use a skill vk-wrapped e o MCP do VK Metrics para criar a retrospectiva de 2026 da minha organização. Pode baixar os vídeos dos meus anúncios para colocar no vídeo. Entregue o vídeo, a capa e a legenda. Não publique nada.

Se você tiver mais de uma organização, inclua o nome no pedido.

## Para seus anúncios aparecerem no vídeo

Prefira usar no computador, pela aba Code do aplicativo do Claude ou pelo Claude Code, e autorize o download dos vídeos quando for pedido. No Claude pela web, a rede costuma bloquear a Meta e o Instagram. Nesse caso, libere `fbcdn.net` e `instagram.com` em Configurações → Capacidades, se a sua conta permitir. Sem esse acesso, o vídeo sai sem os anúncios.

## Instalação opcional no Claude Code

Em uma sessão do Claude Code, use um comando por vez.

```text
/plugin marketplace add marceloatavora/vk-wrapped
/plugin install vk-metrics@vk-metrics-skills
/reload-plugins
/vk-metrics:vk-wrapped
```

## Compatibilidade e privacidade

Versão piloto. A geração depende de um ambiente com Python 3.10+, NumPy, Pillow 10+, FFmpeg com libx264, ffprobe e fonte compatível. Acesso às mídias, execução de código e limites de tempo dependem do provedor. Sem vídeos acessíveis, o bloco de criativos pode ser omitido. O GitHub distribui apenas os arquivos da skill. O processamento acontece no ambiente que executa a skill.

Use apenas dados e criativos autorizados. Não coloque tokens, relatórios, vídeos de clientes ou credenciais em issues ou commits. O exemplo do pacote é fictício. Mapa baseado em Natural Earth.
