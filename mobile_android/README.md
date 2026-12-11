# Ressona Mobile (Android APK / Expo)

Versão mobile nativa construída com **React Native + Expo**, seguindo os mesmos princípios de conforto sensorial do aplicativo web: alvos de toque grandes (`>= 48px`), modos *Calmo*, *Alto Contraste* e *Noturno*, ampliação de letra (120%), animação suave opcional da mascote **Onda**, Acordo sem laudo, Tradutor Literal e Modo Pausa offline.

## Como rodar no celular agora (Expo Go)

```bash
cd mobile_android
npm install
npx expo start
```

Escaneie o QR Code no aplicativo **Expo Go** (Android ou iOS).

## Como gerar o arquivo `.APK` instalável para Android

O perfil `preview` no arquivo `eas.json` já está configurado com `"buildType": "apk"`:

```bash
cd mobile_android
npm install -g eas-cli
eas login
eas build -p android --profile preview
```

Ao concluir o build na nuvem do Expo, o link direto para baixar o `.apk` é exibido no terminal.
