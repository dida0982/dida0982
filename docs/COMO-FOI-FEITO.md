# Como este perfil foi feito

Feito em 17/12/2026 por Guilherme Barros com o Claude, para ter o mesmo visual do [portfólio](https://dida0982.github.io).

## A ideia

O GitHub não aceita CSS, JavaScript nem vídeo de fundo em um README. A saída foi tratar cada seção como um quadro de cinema: uma imagem pronta, com a fonte, as cores e os vídeos do site. Juntos, os quadros repetem a mesma viagem: buraco negro, túnel, planetas, cidade, capacete e Lua.

## Passo a passo

1. **Textos:** vêm de `scripts/dados.mjs` do [repositório do portfólio](https://github.com/dida0982/dida0982.github.io). Assim, o site e o perfil dizem sempre a mesma coisa.
2. **Desenho:** `scripts/gerar.py` monta cada quadro em HTML e tira uma foto com o navegador.
3. **Movimento:** nos quadros do banner, da frase, dos projetos, do astronauta e do contato, o texto é colocado sobre um trecho de vídeo, que vira uma imagem AVIF animada em loop, com 30 quadros por segundo.
4. **Duas versões:** uma larga, para computador, e uma alta, com letras maiores, para telas de até 1011 pixels.
5. **Links:** cada projeto é uma imagem separada, e clicar nela leva ao código. Projetos privados levam ao portfólio.
6. **README:** o mesmo script escreve o `README.md`, com a descrição de cada imagem para leitores de tela.

## Problemas e correções

| Problema | Correção |
| --- | --- |
| Animações travando, com 10 a 12 quadros por segundo | Troca do WebP animado pelo AVIF, com 30 quadros por segundo e arquivos cerca de 4 vezes menores |
| Quadradinhos nas áreas escuras | Também resolvido com o AVIF |
| Astronauta parado | Virou animação, como os outros quadros |
| Nome encostando na borda no celular | Letra um pouco menor nessa versão |
| Gráfico da trajetória difícil de entender | Trocado pela rota de planetas do site |

Quem ativou "reduzir movimento" no sistema, ou usa um navegador sem AVIF, vê as versões paradas.

## Como atualizar

É preciso ter Node.js, FFmpeg, Google Chrome e Python com `playwright`.

```bash
git clone https://github.com/dida0982/dida0982.github.io
git clone https://github.com/dida0982/dida0982
cd dida0982
pip install playwright

# refaz tudo (leva alguns minutos)
python3 scripts/gerar.py ../dida0982.github.io

# ou só alguns quadros: banner, frase, rota, projetos, casos, outros, sobre, tecnologias, contato, botoes
python3 scripts/gerar.py ../dida0982.github.io casos outros
```

Os vídeos de fundo não são de autoria de Guilherme. Veja os [créditos](https://github.com/dida0982/dida0982.github.io/blob/main/CREDITOS.md).
