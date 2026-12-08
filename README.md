# RioTracker 🌊

**Registro offline de observações e recolhimentos declarados nas praias do Rio de Janeiro.** Aplicativo desktop para **Windows e Linux**, inspirado na proposta EcoRio Tracker apresentada para macOS. Esta é uma implementação independente em Python/Tkinter: não utiliza Swift, Core Location, Vision, SpriteKit ou SwiftData.

## O que já funciona

| Recurso | Comportamento |
| --- | --- |
| Praias | Dez praias cariocas com coordenadas de referência aproximadas e seleção em mapa esquemático. |
| Registro | Tipo de resíduo, quantidade, ação, coordenadas, descrição e foto opcional. |
| Offline | SQLite e fotos no armazenamento privado do usuário. Sem conta e sem servidor. |
| Participação | 2 pontos por observação; 10 por recolhimento **declarado**. Totais calculados a partir do histórico. |
| Histórico | Filtro por praia, detalhes, exclusão e exportação CSV. |

**Limites da versão:** o mapa é ilustrativo, sem ruas nem precisão cartográfica; coordenadas são informadas pela pessoa (o botão preenche apenas o ponto aproximado da praia). Não há acesso automático ao GPS, câmera ao vivo ou reconhecimento de resíduos por IA. O app não valida a imagem, a retirada efetiva do lixo ou a entrega para reciclagem. Não existe placar comunitário nem sincronização entre computadores. Não apresente os pontos como prêmio resgatável ou indicador auditado de impacto ambiental.

## Interface em ação

Capturas da versão Linux executada sob um servidor gráfico virtual. Os três registros exibidos são **dados ilustrativos**, criados apenas para mostrar a interface.

![Animação das abas Panorama, Novo registro e Histórico do RioTracker](docs/media/navegacao.gif)

| Panorama das praias e estatísticas | Formulário de novo registro |
| --- | --- |
| ![Janela do Panorama com mapa esquemático e indicadores](docs/media/panorama.png) | ![Janela de novo registro com praia, resíduo, ação e localização](docs/media/novo-registro.png) |

**Histórico e filtro por praia**

![Janela do histórico de registros do RioTracker](docs/media/historico.png)

As imagens são geradas pelo script `scripts/capture_readme.py`, a partir da interface real em Tkinter; o workflow `capture-readme.yml` disponibiliza novas capturas como artefato quando a interface mudar.

## Executar

Instale Python **3.10+** com suporte a Tkinter. Na pasta do projeto:

```bash
python -m riotracker
```

No Ubuntu/Debian, caso o módulo gráfico não esteja instalado: `sudo apt install python3-tk`. No Windows, use a instalação padrão do Python com Tcl/Tk. A aplicação não precisa de bibliotecas Python de terceiros.

## Gerar executável

O projeto contém um workflow em `.github/workflows/build.yml` para gerar artefatos em runners Windows e Ubuntu via PyInstaller. Para gerar localmente:

```bash
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name RioTracker run.py
```

O executável fica em `dist/` e deve ser criado no próprio sistema de destino (Windows gera `.exe`; Linux gera binário ELF). O workflow executa os testes antes de empacotar. Artefatos do workflow não são releases assinadas.

## Dados e privacidade

- Windows: `%LOCALAPPDATA%\RioTracker\tracker.sqlite3` e subpasta `photos`.
- Linux: `${XDG_DATA_HOME:-~/.local/share}/riotracker/tracker.sqlite3` e subpasta `photos`.
- Uma cópia da foto selecionada é guardada localmente; imagens acima de 12 MB são rejeitadas, e uma foto idêntica não pode ser cadastrada duas vezes.
- A exportação CSV contém descrição e coordenadas; compartilhe o arquivo apenas se quiser revelar esses dados. Não há upload automático.
- Excluir um registro remove sua foto copiada e atualiza os pontos. A foto original escolhida pela pessoa não é alterada.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Próximos passos

Integração de geolocalização com consentimento explícito, captura da webcam, modelo local treinado e avaliado para classificar resíduos, mapa geográfico com cache e moderação de ações coletivas. Cada recurso requer validação própria antes de receber alegações de detecção ou impacto ambiental.

## Estrutura

```text
riotracker/
├── riotracker/
│   ├── app.py       # interface desktop
│   ├── data.py      # praias e categorias
│   └── store.py     # SQLite, validação, fotos e CSV
├── tests/
├── run.py
└── .github/workflows/build.yml
```
