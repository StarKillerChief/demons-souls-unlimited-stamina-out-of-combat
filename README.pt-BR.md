<p align="center">
  <img src="docs/cover.jpg" alt="Um cavaleiro de armadura corre pelo Palácio de Boletaria com a barra de stamina cheia" width="100%">
</p>

<h1 align="center">Stamina Ilimitada Fora de Combate</h1>

<p align="center">
  <b>Corra à vontade enquanto ninguém está lutando com você. Em luta, nada muda.</b><br>
  Um mod para o <i>Demon's Souls</i> (PS3) no port de PC <a href="https://github.com/JonathanDC64/Soulbrandt">Soulbrandt</a>
</p>

<p align="center">
  <a href="https://github.com/StarKillerChief/demons-souls-unlimited-stamina-out-of-combat/releases/latest"><b>⬇ Baixar</b></a> &nbsp;·&nbsp;
  <a href="#como-instalar">Instalar</a> &nbsp;·&nbsp;
  <a href="#o-que-foi-testado">Testes</a> &nbsp;·&nbsp;
  <a href="README.md">English</a> | <b>Português</b>
</p>

---

## O que ele faz

| | Fora de combate | Em luta ou contra um chefe |
|---|:---:|:---:|
| **Correr** | **de graça** | custo normal |
| **Rolar, atacar, defender** | custo normal | custo normal |

- Um inimigo que ainda não viu você não conta como luta.
- Depois de uma luta, leva alguns segundos até correr ficar livre de novo.
- Fora de luta a barra enche um pouco mais rápido.
- A ponta da barra se mexe um ponto enquanto correr está livre. É normal.

> **Mod de jogabilidade.** O Soulbrandt deixa o jogo online desligado enquanto ele estiver ligado.

## Como instalar

**Você precisa** do Soulbrandt 0.2.0 ou mais novo, já preparado com a sua própria cópia da versão americana do jogo (BLUS30443). Mais nada.

1. Baixe o `Unlimited-Stamina-Out-of-Combat-1.0.1.zip` em [Releases](../../releases/latest) e extraia **o zip inteiro**, de preferência na pasta onde está o `Soulbrandt.exe`.
2. Feche o Soulbrandt.
3. Abra a pasta `Unlimited Stamina` e dê dois cliques em **`INSTALL.bat`**. Ele acha o Soulbrandt sozinho, ou pergunta onde está.

**Para remover,** feche o Soulbrandt e dê dois cliques em **`REMOVE.bat`**. Ou só desligue o mod na janela Mods do Soulbrandt.

<details>
<summary><b>O Windows disse que protegeu o computador</b></summary>

Clique em *Mais informações* e depois em *Executar assim mesmo*. É o aviso comum para arquivos sem assinatura paga. Todo o código está aqui para quem quiser ler.

</details>

<details>
<summary><b>Com o Demon's Souls Mod Manager</b></summary>

O nosso [Mod Manager](https://github.com/StarKillerChief/demons-souls-mod-manager) mostra este mod e instala com um botão. O `Unlimited-Stamina-Mod-Manager.zip`, também nas Releases, é o arquivo que ele usa. Traz só as diferenças: o mod é montado no seu PC a partir do seu próprio jogo. Sozinho, ele não funciona no Soulbrandt.

</details>

## Seguro para o seu jogo

- **Nunca mexe nos saves, nos arquivos do jogo nem no `Soulbrandt.exe`.**
- Coloca uma pasta na pasta de mods do Soulbrandt e uma linha no `load_order.txt`. Ao remover, as duas saem.
- Não pede administrador e não usa a internet.
- Os outros mods ficam como estão. Se um mod ligado muda os mesmos arquivos de script, ele vem primeiro, e correr ainda gasta stamina naqueles mundos. O instalador diz quais.

## O que foi testado

No jogo (Soulbrandt 0.2.2, 30 quadros por segundo), cada teste com cerca de 5 segundos de corrida, medido na memória do jogo:

| Onde | Stamina gasta por segundo |
|---|:---:|
| Sem o mod | 10,0 |
| **Com ele, ninguém por perto** | **0,0** |
| Com ele, um inimigo lutando com você | 10,0 |
| Com ele, no salão do Phalanx durante a luta | 10,0 |
| **Com ele, no mesmo salão com o Phalanx morto** | **0,0** |

Com um inimigo lutando, rolar gastou 20 pontos e atacar gastou 25, igual ao jogo sem o mod. Depois de se afastar dele, correr voltou a ficar livre.

**Seamless Co-op:** use a versão 1.0.1 ou mais nova, a mesma para todos; a 1.0.0 quebra o co-op (quem morre fica caído, sem mensagem). O conserto foi testado no jogo com as mudanças do co-op colocadas à mão nos scripts: morrer e voltar funciona no Palácio, na Torre de Latria e no Santuário das Tempestades. Correr só fica livre se todos os jogadores tiverem o mod e ninguém estiver em luta.

**Ainda não testado:** uma sessão real de co-op com dois jogadores, outros chefes além do Phalanx, todas as áreas do jogo, outras taxas de quadros, um jogo inteiro do começo ao fim, e mods que não são nossos.

Achou algo estranho? [Abra uma issue](../../issues/new).

## Nenhum arquivo do jogo vem aqui

Este projeto só tem código nosso. O instalador monta o mod com a sua cópia do jogo. **Não compartilhe a pasta que ele monta**: ela tem partes do jogo. Compartilhe esta página.

## Créditos

- **StarKillerChief**: ideia e direção.
- **[Soulbrandt](https://github.com/JonathanDC64/Soulbrandt)**, de JonathanDC64: o port de PC que torna isto possível.
- Feito com ajuda de inteligência artificial (Claude, da Anthropic).

Nosso código está sob a [licença MIT](LICENSE); veja também [THIRD_PARTY.md](THIRD_PARTY.md). Projeto de fã, gratuito, sem ligação com a FromSoftware, a Sony, a Atlus, a Bandai Namco, a Bluepoint ou o autor do Soulbrandt. *Demon's Souls* pertence aos seus donos. A imagem lá em cima foi tirada no jogo, só para mostrar o que o mod faz.
