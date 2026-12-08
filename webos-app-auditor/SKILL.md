---
name: webos-app-auditor
description: Auditar, identificar, explicar, classificar e numerar todos os aplicativos instalados em TVs LG webOS com root; remover, ocultar, desativar ou restaurar apenas apps escolhidos pelo usuário por número. Use quando pedirem lista de apps, debloat seletivo, "apague 3 7 12", limpeza de apps LG, ou restauração de apps ocultos. Não executa debloat automático nem mexe em serviços por padrão.
---

# webOS App Auditor — auditoria e remoção seletiva

Idioma da interação: português brasileiro. TV preferencial: LG QNED82ASG, firmware 33.31.80, webOS 25, com root obtido. **Não suponha que esses dados ainda estejam válidos: confirme no dispositivo.** Plataforma Windows com Codex local. Se não houver conexão à TV, não invente resultados; informe o impedimento e ofereça comandos de coleta local.

## Objetivo e interface

- Se o usuário pedir **"listar apps", "auditar apps", "debloat por seleção"**, colete inventário completo, explique cada app e gere lista **numerada**, sem modificar a TV.
- Se pedir **"apague 3, 7, 12"**, **"remova X, Y"**, **"oculte 5"** ou **"restaure 9"**, use **somente o snapshot numérico mais recente e persistido**, apresente a correspondência número → nome → ID → ação e avalie riscos. Não resolva um número sem snapshot validado.
- Separe **apps visíveis**, **apps de sistema**, **componentes sem ícone/serviços** e **apps homebrew**. Os serviços devem aparecer em um relatório auxiliar e **nunca** fazer parte da seleção de apps, salvo se o usuário pedir auditoria de serviços separadamente.
- **Não realizar alterações por padrão.** Uma lista de números selecionados para apagar é autorização explícita para iniciar ações reversíveis nos apps não críticos, após pré-checagens. Para operações irreversíveis ou de alto risco, pedir confirmação separada usando nomes e IDs exatos.

## Etapa 1 — conectar e descobrir capacidades (somente leitura)

1. Identifique IP da TV informado ou detecte via descoberta não destrutiva. Valide conexão. Falha de ping não basta para declarar TV offline; teste SSH/porta e serviço correspondente.
2. Determine método real de acesso root (SSH, Telnet ou serviço de execução do Homebrew Channel). Priorize SSH, não exponha portas na internet nem altere configuração de rede para obter acesso.
3. Leia modelo, build, versão webOS, shell, permissões, espaço livre, montagens e ferramentas disponíveis. Consulte o Glasshouse já instalado, se houver, **sem presumir a API**.
4. Colete inventário por **mais de uma fonte**: 
   - `luna-send -n 1 -f 'luna://com.webos.applicationManager/listApps' '{}'`
   - `luna-send -n 1 -f 'luna://com.webos.applicationManager/listLaunchPoints' '{}'`
   - Se o aparelho usar outro serviço, descubra a variante real (por exemplo `com.webos.service.applicationmanager`) e consulte documentação local/oficial. `luna-send` pode exigir contexto e permissões específicas.
   - Examine em **somente leitura** os `appinfo.json` dos diretórios de aplicações existentes e as listas usadas pelo Glasshouse/launcher. Busque ícones ocultos e pacotes instalados mas não expostos na Home. Não infira que um manifesto encontrado é aplicativo ativo sem checar o registro.
   - Faça `getAppInfo` para IDs ambíguos ou aplicações com metadados incompletos, se o método estiver disponível.
5. Registre respostas brutas, datas, versão do software e comandos usados no computador. Se dados forem incompletos, sinalize **inventário parcial** e quais fontes falharam.

## Etapa 2 — explicar e classificar

Pesquise cada app desconhecido pelo **ID exato do pacote** em metadados locais, repositórios LG/webOS, Homebrew/Glasshouse e documentação pública. Diferencie fato verificado de inferência; se não encontrar evidência, escreva **"função não confirmada"**. Não invente descrições só pelo nome.

Classifique em:

- **A — App opcional:** instalado pelo usuário, normalmente removível pelo instalador.
- **B — App LG opcional:** recomendação preferencial = **ocultar/desativar de forma reversível**, não apagar arquivos de sistema.
- **C — Componente dependente:** aparenta opcional, mas possui dependências ou impacto indireto; recomenda-se manter até análise adicional.
- **D — Crítico/protegido:** sistema, Home/launcher de recuperação, inicialização, vídeo/áudio, DRM, HDMI/CEC/ARC/eARC, entrada, rede, configurações, instalador, gerenciador de apps, atualizações essenciais para recuperação, root/SSH, Homebrew, Glasshouse e suas dependências. **Nunca remover automaticamente.**
- **? — Não determinado:** verificar mais dados; por padrão manter.

Evite qualquer classificação conclusiva com base somente em prefixo (`com.lge`, `com.webos`, etc.). Documente dependências conhecidas e prováveis, inclusive efeitos sobre HDMI, TV aberta, inputs, streaming, voz, ThinQ e integrações. Não misture telemetria (serviços/endpoints) com aplicativos de tela: trate em auditoria separada.

## Etapa 3 — lista numerada para o usuário

1. Gere, em pasta de trabalho local, `inventory-<timestamp>.json`, `inventory-<timestamp>.csv`, `inventory-<timestamp>.md` e `latest-inventory.json`, com número estável, nome, ID real, versão, origem, categoria, descrição, dependências, recomendação, risco, evidência e método de reversão.
2. Ordene por categoria e nome; **numere sequencialmente TODOS os itens do inventário**, sem redefinir números entre mensagens. Os números só mudam quando o usuário pedir novo inventário; versões antigas são snapshots imutáveis.
3. Na conversa apresente todos os **apps** em uma tabela ou blocos paginados de no máximo ~40 entradas, **sem ocultar itens só por serem de sistema**; continue até cobrir todos, ou ofereça arquivo completo mais resumo se o volume for alto.
4. Modelo:

   | Nº | App | O que faz | Tipo | Recomendação | Risco |
   |---:|---|---|---|---|---|
   | 1 | Nome real | Função verificada | B | Ocultar | Baixo |

5. Mostre o **ID real de cada app** no CSV/JSON, e na conversa sob demanda ou em coluna adicional. Para ambiguidade entre apps com mesmo nome, sempre exiba IDs completos.
6. **Não classifique um app como seguro para remoção sem justificar**. Marque de forma visível os protegidos. Termine o inventário convidando à seleção: `Apague 3, 7 e 12`, `Oculte 5`, `Explique 9` ou `Restaure 4`.

Opcional: se as saídas forem JSON ou texto Luna, utilize `scripts/build_inventory.py` para consolidá-las em arquivos numerados. Este script **nunca altera a TV** e não determina por si só segurança/descrição dos pacotes: você deve enriquecer o inventário com pesquisa.

## Etapa 4 — "apague números X, Y e Z"

1. Abra `latest-inventory.json` do **mesmo aparelho**; valide identidade de TV e ausência de atualização/alteração de apps desde o snapshot. Se não houver snapshot ou houve mudanças, **não execute nada** antes de reconstruir mapa e mostrar nova numeração.
2. Mostre **número → nome → ID exato → método planejado → grau de risco**. Verifique dependências individualmente. Nunca faça correspondência fuzzy ou substitua IDs.
3. Faça backup dos metadados pertinentes e configurações de app/launcher, e **registre a opção concreta de restauração**. Apenas desinstalar um app não garante recuperar seus dados; avise quando isso importar. Salve backup **fora da TV**.
4. Prefira, nesta ordem:
   - App removível pelo gerenciador nativo: use método instalado e **documentado** de `com.webos.appInstallService/remove` ou `/dev/remove` quando apropriado, confirmando permissões e escopo antes. Consulte `references/webos-apis.md`.
   - App LG de sistema: recurso de ocultação do **Glasshouse** se comprovadamente disponível e reversível nessa versão; em alternativa método de hide que use a lista de aplicativos bloqueados da LG, verificado para a versão atual. **Não faça remoção física** de `/usr`, partições ROM ou pacotes protegidos.
   - Se nenhuma opção segura existir: reporte `não executado` e motivo. Não improvisar `rm -rf`, bind mounts não testados, alterações permanentes em partição de sistema, nem restart forçado do gerenciador de apps.
5. Para comandos de appinstalld com `subscribe`, aguarde evento final (não trate `returnValue: true` inicial como comprovação de remoção); verifique que o app sumiu do inventário **ou** ficou oculto, conforme planejado. Reiniciar apenas quando necessário e autorizado.
6. Executar **somente** IDs escolhidos. Se houver itens classificados D ou ? ou risco alto, interrompa **apenas esses** e peça autorização/análise separada; não bloquear automaticamente os itens seguros que o usuário já autorizou.
7. Log de cada mudança com número do snapshot, ID, estado anterior, ação, método, status e rollback correspondente. Ao final, reenumere o inventário **somente se o usuário pedir**; a lista original deve continuar auditável para a sessão atual.
8. Em toda remoção de aplicativos, verificar ao menos que Home, controle remoto, fontes HDMI, conectividade, Homebrew e Glasshouse permanecem acessíveis.

## Etapa 5 — restauração

Aceite `restaure X` usando registro de ações anterior, não numeração de lista regenerada. Para apps ocultos, desfaça a regra e teste. Para apps removidos, reinstale por fonte oficial/IPK de backup apenas se confirmado e disponível; não prometa restauração de dados sem backup. Registre o estado final.

## Regras absolutas

- Sem exclusão em massa, sem `rm -rf` e sem scripts remotos via pipe para shell.
- Nenhuma atualização/downgrade de firmware, alteração do root, desativação de SSH ou de Homebrew por esta skill.
- Never modify apps/serviços não selecionados; scripts de bloqueio de telemetria ficam fora do escopo.
- Não assuma que `listLaunchPoints` equivale a **todos** os aplicativos; combine registros e manifests.
- Não faça scan destrutivo, persistência extra, credenciais em logs, ou acesso externo sem necessidade.
- Se dados ou ferramentas estiverem indisponíveis, informe limitação e preserve estado atual.

## Referências locais

- `references/webos-apis.md`: endpoints oficiais, limitações de remove e técnicas reversíveis.
