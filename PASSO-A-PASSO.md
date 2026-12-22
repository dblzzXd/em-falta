# Em falta: passo a passo pelo celular

São 4 partes. As partes 1 e 2 levam uns 20 minutos. Faça uma vez só.

## Parte 1. Banco de dados (Firebase, grátis)

No Safari, abra **console.firebase.google.com** com a sua conta Google.

1. Toque em **Criar projeto**. Nome: `em-falta`. Pode desligar o Google Analytics.
2. No menu, abra **Firestore Database** e toque em **Criar banco de dados**. Local: `southamerica-east1 (São Paulo)`. Escolha **modo de produção**.
3. Ainda no Firestore, abra a aba **Regras**. Apague tudo, cole o conteúdo do arquivo `firestore.rules` (está no fim deste guia) e toque em **Publicar**.
4. No menu, abra **Authentication** e toque em **Começar**. Escolha **E-mail/senha**, ative a primeira opção e salve.
5. Na aba **Usuários**, toque em **Adicionar usuário** e crie dois. O e-mail é só um nome de acesso, tem de ser exatamente assim:
   - `tablet@example.com`, com a **senha dos tablets** (você digita uma vez em cada tablet)
   - `admin@example.com`, com a **senha do gerente** (só você sabe)

   Use senhas fortes, com 10 letras e números ou mais, e diferentes uma da outra. Anote num lugar seguro e não mande em conversa nenhuma.
6. Toque na engrenagem, **Configurações do projeto**. Em **Seus aplicativos**, toque em `</>` (Web). Apelido: `em-falta`. Não marque Hosting. Copie o bloco `firebaseConfig` que aparece. Esse bloco não é senha, pode ser enviado ao Claude.

## Parte 2. Onde o aplicativo é montado (GitHub, grátis)

1. Crie uma conta em **github.com**.
2. Crie um repositório chamado `em-falta`, **público** e vazio. O código fica visível, mas nele não há nome, foto nem senha de ninguém. Quem protege os dados são as regras da Parte 1.
3. No repositório, abra **Settings**, **Pages**. Em **Source**, escolha **GitHub Actions**.
4. Em **Settings**, **Secrets and variables**, **Actions**, toque em **New repository secret**. Nome: `CHAVE_APP`. Valor: o texto inteiro do arquivo `chave-do-app.txt`. Essa chave permite atualizar o app nos tablets sem desinstalar. Guarde o arquivo e não mostre a ninguém.
5. O Claude coloca o projeto no repositório e o GitHub monta o APK sozinho, em uns 5 minutos.

## Parte 3. O seu celular

1. No Safari, abra `https://SEU-USUARIO.github.io/em-falta/`
2. Digite a **senha do gerente**.
3. Toque em **Escolher arquivo** e pegue `dados-iniciais.json`. Ele traz equipe, fotos, cardápio e sugestões.
4. Toque em **Compartilhar** e depois em **Adicionar à Tela de Início**.
5. Entre como admin e crie a senha do painel.

No iPhone o pop-up só aparece com o app aberto.

## Parte 4. Cada tablet

Faça em **um tablet só**, teste, e depois repita nos outros.

1. **Samsung costuma barrar APK:** em **Configurações**, **Segurança e privacidade**, desligue o **Bloqueador automático**. Religue quando terminar.
2. No Chrome do tablet, abra `https://github.com/SEU-USUARIO/em-falta/releases/latest/download/em-falta.apk`
3. Abra o arquivo baixado. Libere a instalação pelo Chrome e, se o Play Protect perguntar, confirme.
4. Abra o **Em falta** e toque nos botões amarelos, um por um, até ficarem verdes:
   - Aparecer sobre outros apps
   - Mostrar notificações
   - Bateria sem restrição
5. Se "Aparecer sobre outros apps" estiver apagado: **Configurações**, **Aplicativos**, **Em falta**, três pontinhos, **Permitir configurações restritas**. Volte e tente de novo.
6. Em **Configurações**, **Bateria**, **Limites de uso em segundo plano**, ponha o Em falta em **Apps nunca suspensos**.
7. Digite a **senha dos tablets** e entre com o nome do garçom.

### Teste antes de repetir nos outros

- [ ] Com o app de pedidos aberto no tablet, mande um aviso pelo seu celular. O pop-up aparece por cima, com som.
- [ ] Saia do pop-up sem tocar em Entendi. Ele volta em até 15 segundos.
- [ ] Apague a tela, espere 10 minutos e mande outro. A tela acende.
- [ ] Reinicie o tablet, não abra o app e mande outro. O pop-up aparece.

## Para mudar alguma coisa depois

Abra o repositório no Claude Code e peça em português. Quando ele enviar a mudança, o APK novo sai no mesmo link. No tablet, baixe e instale por cima.

## Conteúdo de firestore.rules

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    function gerente() { return request.auth != null && request.auth.token.email == 'admin@example.com'; }
    function equipe() { return gerente() || (request.auth != null && request.auth.token.email == 'tablet@example.com'); }
    // equipe, senhas cifradas, cardápio, sugestões, fotos e lembrete: só o gerente muda
    match /config/{resto=**} { allow read: if equipe(); allow write: if gerente(); }
    // avisos: os tablets lançam e marcam "visto"; só o gerente apaga
    match /avisos/{id} { allow read, create, update: if equipe(); allow delete: if gerente(); }
  }
}
```
