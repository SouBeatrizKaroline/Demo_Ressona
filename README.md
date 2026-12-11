# Ressona

Aplicativo web e mobile neuroinclusivo de comunicação literal, combinados de trabalho sem laudo e organização de equipes com **IBM Qiskit (QAOA)**.

Projetado prioritariamente para **pessoas com TEA e pessoas neurodivergentes**, oferecendo previsibilidade, baixo estímulo visual, privacidade por padrão (LGPD) e autonomia cotidiana, ao mesmo tempo em que beneficia lideranças e colegas neurotípicos.

## Experiência pensada para conforto sensorial

- **Mascote Onda (4 frames + animação suave opcional):** guia o usuário passo a passo com linguagem 100% literal, frames dedicados em `assets/mascot_frames/` (*acolhedor*, *focado*, *em sintonia* e *pausa*) e movimento lento opcional que respeita `prefers-reduced-motion` e nunca pisca.
- **Barra de conforto sensorial:** alternância imediata entre *Modo Calmo*, *Alto Contraste (WCAG AAA)*, *Modo Noturno*, *Letra 120%*, *Animação suave* e *Modo Pausa* (respiração 4/4/4 com aviso pronto para a equipe).
- **Layout responsivo e versão mobile Android:** adaptado para celulares, tablets e telas amplas, além da pasta dedicada `mobile_android/` pronta para Expo Go e geração de `.APK` via EAS Build.

## Funcionalidades principais

1. **Meu Acordo (sem laudo / LGPD):** escolha em 1 minuto de 5 combinados práticos (canal de comunicação, reuniões, foco/pausas, feedback e mudança de prioridade) e energia disponível no dia, gerando um cartão pronto para copiar e um link compartilhável codificado localmente em Base64URL (`?acordo=...`).
2. **Tradutor Literal:** motor determinístico local com exemplos reais de Tecnologia, Administrativo, Financeiro e Atendimento que identifica termos vagos ("pra ontem", "dá uma olhada", "toque a mais") e gera passos literais e respostas prontas sem desgaste de masking.
3. **Plano da Equipe (IBM Qiskit QAOA):** transforma os combinados operacionais e o limite de energia da equipe em um problema **QUBO / Hamiltoniano de Ising** resolvido com circuito **QAOA** no IBM Qiskit, exibindo primeiro o resultado humano (redução de atrito cognitivo, equilíbrio de carga e guia de 30/60/90 dias para a liderança) e deixando o circuito **OpenQASM 3.0**, benchmark exato e simulação de ruído NISQ em um painel opcional expansível.

## Como publicar o WebApp gratuitamente (Streamlit Community Cloud)

1. Acesse [share.streamlit.io/deploy](https://share.streamlit.io/deploy) e conecte sua conta do GitHub.
2. Preencha:
   - **Repository:** `SouBeatrizKaroline/Demo_Ressona`
   - **Branch:** `main`
   - **Main file path:** `streamlit_app.py`
   - **App URL:** `demo-ressona` (ou `ressona-app`)
3. Em **Advanced settings**, mantenha **Python 3.14** (já configurado em `.python-version` e `qiskit>=2.4.0` no `requirements.txt`) e deixe **Secrets** vazio.
4. Clique em **Deploy!** e aguarde a instalação automática do Qiskit.

## Como rodar localmente e executar QA

```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
streamlit run streamlit_app.py
```

## Estrutura do projeto

```text
Demo_Ressona/
├── .streamlit/config.toml              # Tema visual calmo
├── assets/
│   ├── onda_mascote.svg                # Mascote vetorial principal
│   └── mascot_frames/                  # 4 frames da mascote Onda
├── mobile_android/                     # App React Native / Expo + perfil APK (eas.json)
├── src/
│   ├── domain/
│   │   ├── agreement.py                # Acordo sem laudo, Base64URL e guia 30/60/90
│   │   └── translator.py               # Tradutor literal de demandas vagas
│   ├── quantum/
│   │   └── qaoa_engine.py              # Motor QAOA/QUBO/Ising com IBM Qiskit + NISQ
│   └── ui/
│       ├── mascot.py                   # Expressões SVG e animações suaves da Onda
│       └── styles.py                   # CSS responsivo e acessível (3 modos)
├── tests/test_ressona.py               # Suíte de QA com 12 testes automatizados
├── streamlit_app.py                    # WebApp principal
├── requirements.txt                    # qiskit>=2.4.0, streamlit, numpy, scipy
└── .python-version                     # 3.14
```

## Licença

MIT
