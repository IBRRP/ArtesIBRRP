# Protocolo de Briefing (`grill-me`)

Antes de criar qualquer arte, valide o briefing completo. **Nunca deduza ou invente** nenhum campo ausente. Se faltar qualquer informação obrigatória, conduza uma entrevista em rodadas objetivas no estilo `grill-me` (apresentando recomendações claras para acelerar a resposta).

## 6 Campos Obrigatórios

| # | Campo | Regra de Validação |
| --- | --- | --- |
| 1 | **Ministério do Evento** | Deve corresponder a uma pasta existente na raiz (excluindo `_logos` e `_imagemRef`). Se a pasta não existir, **questione** antes e confirme se deseja criá-la. |
| 2 | **Nome do Evento** | Título principal que identifica o evento e comporá o nome do arquivo. |
| 3 | **Informações do Evento** | Textos essenciais que devem constar no banner (ex.: preletor, tema, versículo, faixa etária, observações). |
| 4 | **Data e Hora do Evento** | Data completa (`YYYY-MM-DD` / dia da semana) e horário de início (e término, se houver). |
| 5 | **Local do Evento** | Pode ser descritivo (*"Será na Casa Azul"*), endereço completo ou ambos. |
| 6 | **Descrição e Tom da Arte** | Direção visual esperada, atmosfera, estilo e público-alvo. |

## 3 Confirmações Rápidas Opcionais (na mesma rodada)

Sempre que já precisar perguntar algo (ou antes de gerar a primeira amostra `v0`), ofereça confirmações rápidas opcionais com recomendação:

1. **Logotipos (`_logos/`):** Qual(is) logo(s) aplicar (igreja + ministério, se houver) e em qual versão (clara/escura, conforme contraste do fundo).
2. **CTA / Inscrição / Valor:** Se haverá QR Code, link curto, valor de inscrição ou chamada para ação específica.
3. **Reaproveitamento (`_imagemRef/`):** Se existem fotos ou elementos já salvos em `_imagemRef/` para reaproveitar nesta arte.

## Formato de Rodada (`grill-me`)

Agrupe apenas os itens pendentes (numerados), sempre com uma recomendação prática:

```markdown
❓ **Q1 — Ministério**: A pasta `Casais` ainda não existe na raiz. Deseja criá-la agora para este evento?
➡️ **Recomendado:** Sim, criar a pasta `Casais` e salvar as artes lá.

❓ **Q2 — Data, Hora e Local**: Qual a data exata, horário e local do evento?
➡️ **Recomendado:** Informar dia/mês, horário de início e se será no templo principal ou outro endereço.
```

Critério de conclusão: só avance para a geração da amostra `v0` quando todos os **6 campos obrigatórios** estiverem explícitos e a pasta do ministério estiver confirmada.
