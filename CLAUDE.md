# Em falta

Aplicativo de restaurante: o garçom avisa o que acabou e todos os tablets recebem um pop-up na hora. O dono não é programador e usa o celular: fale em português simples, um passo de cada vez, sem termos técnicos.

## Como é feito
- `referencia/original.html`: o app que já está em uso. É o modelo das telas. **Não edite.**
- `web/index.html` e `web/pop.html`: **gerados** por `python3 ferramentas/gera-web.py` a partir do original. Para mudar uma tela, mude o gerador (lista `TROCAS`) e rode de novo.
- `web/firebase.js`: liga a página ao Firebase (Auth + Firestore) e às telas da primeira vez.
- `android/`: aplicativo dos tablets, em Java. Mostra `web/` numa WebView; `Servico` fica ligado e abre `PopActivity` por cima dos outros apps; `Regras.java` decide quem recebe.
- `web/fora.html` + `Fora.java`: página sem tela que o `Servico` deixa aberta para ouvir os avisos com o app fechado, com o mesmo login da tela. `Banco.java` (Firebase em Java) é o caminho reserva.
- `TesteActivity`: segurar o dedo no ícone > "Testar avisos". Mostra em que ponto o aviso para.
- O gerente usa a mesma pasta `web/` publicada no GitHub Pages, no iPhone.
- `.github/workflows/montar.yml`: a cada push na `main` monta o APK, publica em Releases e publica o site.

## Regras do projeto
- As telas têm de continuar iguais ao original. Depois de mexer em `web/`, rode `python3 testes/telas.py`: tudo tem de dar OK.
- Mudou a regra de quem recebe pop-up? Ela existe em dois lugares: `popup()` na página e `Regras.java`. Mude os dois e rode `testes/RegrasTeste.java`.
- Mexeu em `android/` ou `web/fora.html`? Envie para um ramo `teste-*`: o GitHub usa o app num Android simulado, com banco de mentira. Nunca teste contra o Firebase de verdade.
- O APK aceita duas contas na primeira abertura: a dos tablets e, em "Sou o gerente", a do gerente (`Banco.gerente`). No aparelho do gerente, "Sair" silencia os avisos.
- Silenciar tablets: `config/equipe.mudos=[{n,t}]`. Existe em dois lugares: `calado()` na página e `Banco.silenciado()`. Entrar com a senha desfaz o silêncio naquele tablet, menos no Bar.
- Aviso de versão nova: o GitHub grava `versao.json` no site depois que o APK está no ar; a tela de entrada compara com `Tablet.versao()`.
- Avisos livres: `status:'aviso'` na coleção `avisos`, com o texto em `item`; ao tirar vira `status:'fim'`. Só o gerente manda. As mudanças do pop-up ficam em `POPUP` no gerador, que vale para a página e para `pop.html`.
- Acesso do bar: quem se chama "Bar" na equipe (ou tem a palavra "bar" no nome) é um garçom com os botões "Voltou" e "Não voltou". Só a tela separa os dois; no Firestore é a mesma conta dos tablets.
- Dois acessos no Firebase: `tablet@example.com` (lança e marca visto) e `admin@example.com` (tudo). Os e-mails estão em `web/firebase.js` e em `firestore.rules`. Quem protege os dados são as regras do Firestore; a senha de 4 números é só a trava do dia a dia.
- O repositório é público: nunca coloque aqui nomes, fotos, senhas, `dados-iniciais.json` nem a chave do app. O conteúdo de `web/firebase-config.json` pode ficar público, é assim que o Firebase funciona.
- O vermelho, o amarelo e a letra Barlow são a identidade do app. Não troque.
