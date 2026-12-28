# Bicho 25 — observatório histórico

Painel descritivo da PT Rio e Federal: 25 grupos, frequência, ausências, filtros de datas e horários, dois destaques estatísticos, transições entre extrações (puxadas), histórico e importação de CSV. Não recebe apostas, não calcula vantagem preditiva e não garante acertos. A base individual embutida permanece parcial; resumos históricos agregados não substituem os registros individuais.

## Publicação

1. Crie um repositório dedicado `bicho25`, com branch padrão `main`.
2. Envie todos os arquivos, inclusive a pasta oculta `.github`. Não envie apenas o ZIP.
3. Em Settings > Pages > Source escolha **GitHub Actions**. Em Settings > Actions > General confirme permissões de escrita do workflow quando permitido. O site Pages será público; verifique a elegibilidade do plano e as regras de uso.
4. Na aba Actions, execute manualmente `Publicar observatorio` e confira os logs e a URL de implantação.
5. Somente após confirmar autorização do provedor para coleta automatizada e republicação, configure a variável de repositório `RIO_AUTORIZADO=1` em Settings > Secrets and variables > Actions > Variables. Sem ela, a coleta RJ permanece desabilitada. A consulta Federal usa o endpoint público da Caixa; verifique disponibilidade e termos de reutilização.

O agendamento solicita execução duas vezes por hora (minutos 07 e 37 UTC). GitHub Actions pode atrasar ou omitir execuções e desativar agendamentos por inatividade. O histórico novo fica em `docs/data/results.json`, deduplicado por data, extração e posição. A cada execução, o workflow salva a base e republica o painel. O navegador consulta o JSON a cada minuto quando aberto. Não existe garantia de disponibilidade contínua.

Não foi publicado nem testado contra as fontes reais neste ambiente. O histórico retroativo completo não foi importado. O painel preserva dados anteriores em caso de falha de consulta, mas é preciso monitorar os logs e cobertura das fontes. Não use informações de frequência ou ausência como previsão de aposta.
## Matemática dos horários
A aba nova compara primeiros prêmios (ou uma posição selecionada) de duas extrações do RJ no mesmo dia, somente em ordem temporal. Frequências condicionais versus dias sem o grupo de origem, IC Wilson, teste exato de Fisher com ajuste de Bonferroni de 25 grupos por filtro, divisão cronológica 70/30 e log loss frente aos modelos uniforme e marginal. Exige 30 observações em cada grupo no treino e no teste e significância ajustada nos dois; não oferece indicações de aposta ou vantagem comprovada. A base individual é parcial e a cobertura deve ser verificada. Não altera a coleta nem usa dados agregados como pares.
