# QA · Reel "Ah, mas Paris é muito cara..." · REV1 (18/12/2026)

**Veredito: ajustar antes de postar.** Falta só pôr a música no Edits. Uma conferência humana também: o Diego precisa olhar o gancho (Diego de costas) e o último lugar antes da CTA, que é plano fechado.

**Pedido do Diego (18/12/2026):** "Use o mesmo formato pra fazer um reels de Paris." e, depois: "não coloque comida não, só pontos turísticos."

## Formato (o mesmo de Florença REV3 e Amsterdam REV6)

- 1080 × 1920, **24 qps** (a taxa dos brutos de Paris, iPhone 17 Pro; os de 24000/1001 ganham 1 quadro repetido a cada ≈ 42 s), HEVC Main 10, HLG / BT.2020 (`arib-std-b67`), tag `hvc1`, igual aos brutos, sem conversão nem ajuste de cor. Faixa de áudio muda (AAC): sem voz, sem música, sem `keen`.
- 36,50 s, 876 quadros: gancho 3,0 s · 11 lugares de 2,5 s · Torre Eiffel brilhando 3,0 s · CTA 3,0 s.
- Estabilização só por translação (correlação de fase, média móvel de 21 quadros, 4% de margem). Nenhum corte encostou no limite da margem. Sem rotação, sem zoom, sem velocidade alterada.
- Texto (padrão do Diego de 14/12/2026): Montserrat, centrado em x 540, linhas ≤ 808 px, dentro de x 72–944 e y 256–1440, contorno preto e **sem sombra** (pedido de 15/12). "0 euros" em amarelo `#FFC21A` (exceção do formato; o DS V2 só entra no CTA e aqui o CTA também é Montserrat, como em Amsterdam e Florença). Cada texto entra e sai com o corte.
- **Sem comida** (pedido do Diego): só pontos turísticos. Os clipes do almoço no Le Petit Bouillon Pharamond (IMG_3079, IMG_3082) **não entram**.

## Linha do tempo

| De–até (s) | Corte | Texto na tela | Fonte | Entrada (s) | Gravado em (17/03/2026 → dd/mm) | Tremor / correção máx. |
|---|---|---|---|---|---|---|
| 0.0–3.0 | gancho_louvre | AH, MAS PARIS É MUITO CARA... | IMG_3019 | 2.10 | 17/03, 14h24 | 3.78 px / 8.2 px |
| 3.0–5.5 | marte | Campo de Marte · 0 euros | IMG_2762 | 2.00 | 17/03, 11h48 | 1.54 px / 3.2 px |
| 5.5–8.0 | trocadero | Trocadéro · 0 euros | IMG_2787 | 1.00 | 17/03, 12h14 | 1.49 px / 0.7 px |
| 8.0–10.5 | arco | Arco do Triunfo (por fora) · 0 euros | IMG_2860 | 0.00 | 17/03, 12h53 | 1.36 px / 1.7 px |
| 10.5–13.0 | champs | Champs-Élysées · 0 euros | IMG_2899 | 3.50 | 17/03, 13h27 | 4.45 px / 2.9 px |
| 13.0–15.5 | concorde | Praça da Concórdia · 0 euros | IMG_2912 | 0.90 | 17/03, 13h48 | 1.16 px / 1.2 px |
| 15.5–18.0 | tulherias | Jardim das Tulherias · 0 euros | IMG_2958 | 1.00 | 17/03, 14h11 | 1.34 px / 6.2 px |
| 18.0–20.5 | louvre | Pátio do Louvre (por fora) · 0 euros | IMG_3023 | 1.90 | 17/03, 14h27 | 1.68 px / 4.8 px |
| 20.5–23.0 | terraco | Terraço da Galeries Lafayette · 0 euros | IMG_3046 | 3.80 | 17/03, 14h59 | 8.65 px / 19.9 px |
| 23.0–25.5 | notredame | Notre-Dame · 0 euros | IMG_3110 | 0.90 | 17/03, 17h32 | 7.01 px / 3.3 px |
| 25.5–28.0 | nd_dentro | Notre-Dame por dentro · 0 euros | IMG_3125 | 0.30 | 17/03, 17h51 | 2.75 px / 3.9 px |
| 28.0–30.5 | panteao | Panteão (por fora) · 0 euros | IMG_3133 | 0.10 | 17/03, 18h46 | 3.11 px / 6.0 px |
| 30.5–33.5 | final_torre | 30,5–33,5 s: Torre Eiffel brilhando | IMG_3172 | 0.50 | 17/03, 20h00 | 0.19 px / 0.6 px |
| 33.5–36.5 | final_cta | 33,5–36,5 s: CTA | IMG_3171 | 1.00 | 17/03, 20h00 | 0.41 px / 1.2 px |

Gancho: "AH, MAS PARIS / É MUITO CARA..." + "Olha quanto custa ver isso:". CTA (33,5–36,5 s): "Salva pra sua viagem" / "Segue @primeirodiaem" / "Toda cidade tem um primeiro dia.". O último lugar (30,5–33,5 s) é a Torre Eiffel brilhando, no plano aberto, e a CTA vem sobre o mesmo brilho em plano fechado. Tempos, recortes e medidas em `tempos.json`; textos em `textos.json`; IDs do Drive, hora e GPS de cada fonte em `../fontes_drive.tsv`. Contato dos cortes em `qa_frames/cortes.jpg` (convertido para SDR só para olhar).

## Verificação dos lugares (GPS do acervo) e de "0 euros"

Todos os lugares foram conferidos pelo GPS do arquivo (`../fontes_drive.tsv`) e pela linha do tempo do acervo (`acervo/paris/linha_do_tempo.md`). Pesquisa na web em 18/12/2026:

| Lugar | O que o texto diz | Fonte |
|---|---|---|
| Notre-Dame, por fora e por dentro | 0 euros: entrada gratuita, reserva de horário opcional (as torres e as visitas guiadas são pagas e não aparecem) | [Notre-Dame, "Planifiez votre visite" / entrada gratuita](https://www.paris-notredame.com/fr/planifiez-votre-visite/amp/) · [10 atividades gratuitas](https://www.paris-notredame.com/fr/tickets/free-things-to-do-notre-dame/). Uma página do mesmo site (reservas) responde "Não" à pergunta "A entrada é gratuita?"; a maioria das páginas, incluindo o que o Diego disse no dia (IMG_3113, transcrição automática: "acho que a gente vai conseguir entrar porque é gratuito"), diz que é gratuita. Confirmar no site oficial da diocese antes de postar |
| Terraço da Galeries Lafayette | 0 euros: acesso gratuito, sem ingresso nem reserva, pelo andar da loja (fora do período da pista de gelo; fecha com mau tempo) | [Galeries Lafayette Haussmann, "The rooftop"](https://haussmann.galerieslafayette.com/en/the-terrace-at-galeries-lafayette) |
| Arco do Triunfo (por fora) | só a fachada e o entorno; subir ao terraço é pago (guias de 2026 citam €16 a €22, conforme a época; o vídeo não mostra preço) | [Visit Paris Region, Arc de Triomphe](https://www.visitparisregion.com/en/arc-de-triomphe) |
| Pátio do Louvre (por fora) | só o pátio e a fachada; o museu é pago (entrada geral de €22 a €32 conforme a residência, desde 14/01/2026) | [Louvre, admission](https://www.louvre.fr/en/hours-admission-directions/admission) |
| Panteão (por fora) | só a fachada e a cúpula vistas da rua; entrar é pago | [Panthéon, tarifas 2026](https://www.artvisitguide.com/pantheon-paris-tickets-guide/) |
| Campo de Marte, Trocadéro, Champs-Élysées, Praça da Concórdia, Jardim das Tulherias | espaços públicos abertos, sem ingresso (a Torre Eiffel em si é paga para subir; no vídeo aparece só de longe) | local público; sem página oficial de tarifa |
| Torre Eiffel brilhando | 0 euros: o brilho de 5 minutos a cada hora, de noite, se vê da Pont de Bir-Hakeim sem pagar | gravado às 20h00 de 17/03/2026 (IMG_3171 e IMG_3172) |

Nada pago aparece por dentro. Os preços do Louvre, do Arco e do Panteão são os atuais de 2026; **o vídeo não mostra nenhum preço deles**, só "(por fora)". Não houve revisão humana dos preços, e a regra do CLAUDE.md (9) é "dados reais": só entra "0 euros" onde a fonte acima confirma.

**Jardim de Luxemburgo fica de fora**: estava fechado no dia ("infelizmente a gente não conseguiu entrar", IMG_3134), e não foi visitado.

## Escolha dos planos

Critério (o mesmo de Florença): cada lugar no plano que melhor o identifica, plano estável, nada torto, sem tremor forte. O tremor da tabela é medido nos quadros recortados (px por quadro); a correção máxima é o que a estabilização mexeu (limite 22 px). Rolagem medida por linhas quase verticais (`torto.py`) e conferida a olho no contato; as medidas altas nas fotos da Torre Eiffel (Campo de Marte, CTA) vêm da perspectiva de quem olha para cima (as pernas da torre convergem), não de câmera torta.

- **Gancho (IMG_3019, 2,10–5,10 s):** o Diego de costas, mochila preta e camiseta preta, andando até a Pirâmide do Louvre. Ele entra no quadro pela direita e, no fim, aponta para a pirâmide. É a identificação que já constava na QA do Reel de Paris anterior. O texto do gancho não diz quem anda. A pirâmide não é nomeada na tela, então o Louvre aparece de novo mais adiante só como "Pátio do Louvre (por fora)" no plano da Marina andando no pátio (IMG_3023).
- **Campo de Marte (IMG_2762):** primeiro lugar, como o Diego já decidira no Reel de Paris anterior (Campo de Marte é o primeiro ponto). Plano mais aberto, com a torre no centro. Corte do trecho em que a câmera para (2,0 s em diante). O IMG_2765, descartado antes, continua descartado: cortava o topo da torre.
- **Trocadéro (IMG_2787):** o plano mais parado do dia (tremor 0,4), com os jardins e a Torre Eiffel.
- **Arco do Triunfo (IMG_2860):** o arco inteiro, centralizado, e uma van no primeiro plano (não esconde o monumento). Texto "(por fora)".
- **Champs-Élysées (IMG_2899, 3,5–6,0 s):** a alameda com árvores e bandeirolas. É o plano mais balançado do vídeo (tremor de 4,5 px por quadro depois do recorte, câmera andando); a estabilização segura e a correção ficou em 2,9 px. Se o Diego achar ruim, troque pelo IMG_2886 (Champs com a obra da Louis Vuitton), que é menos bonito.
- **Praça da Concórdia (IMG_2912):** a Fontaine des Mers e a colunata. Escolhi a fonte no lugar do obelisco porque os planos do obelisco (IMG_2906, IMG_2907) tinham tremor de 4 a 6 px; o obelisco aparece só em IMG_2925 (parado, mas o obelisco fica cortado na borda).
- **Jardim das Tulherias (IMG_2958):** uma mulher de jaqueta preta e jeans andando de costas (a Marina, pela roupa igual à do almoço; o Diego confirma), com a ala do Louvre ao fundo. A Marina é parceira de viagem e pode aparecer (CLAUDE.md, 2).
- **Pátio do Louvre (IMG_3023):** a mesma mulher (a Marina, pela roupa) atravessando o pátio, com o palácio e as pirâmides pequenas ao fundo.
- **Terraço da Galeries Lafayette (IMG_3046, 3,8–6,3 s):** a Opéra Garnier vista do terraço. O corte do início da primeira versão (5,0 s) tinha a Opéra cortada na borda; foquei à esquerda (foco x 0,40). Tremor de 8,6 px por quadro por causa da panorâmica da câmera; correção máxima de 19,9 px, **perto do limite de 22 px**, mas nenhum quadro passou dele.
- **Notre-Dame (IMG_3110):** a fachada das torres, com a multidão da praça. A fachada ocupa exatamente a largura do recorte 9:16; por isso não dá para aproximar sem cortar uma torre.
- **Notre-Dame por dentro (IMG_3125):** a rosácea e os vitrais. É o plano mais forte visualmente. O vídeo não mostra a missa que acontecia lá dentro.
- **Panteão (IMG_3133):** a cúpula na luz do fim de tarde. Corte de 2,5 s de um clipe de 2,71 s.
- **Torre Eiffel brilhando (IMG_3172):** plano aberto, tremor 0,2 px por quadro. **CTA (IMG_3171):** plano fechado, as luzes da torre piscando. Foi necessário juntar dois planos porque o plano aberto (IMG_3172) só tem 4,75 s e o final pedia 6 s. Os dois são do mesmo minuto (20h00), mas **o vídeo não mostra os dois como contínuos**: IMG_3172 é das 20h00m46 e IMG_3171 das 20h00m27.

## O que ficou de fora

- **Comida** (pedido do Diego). Os clipes do almoço no Bouillon Pharamond ficam guardados: IMG_3079 (Marina comendo) e IMG_3082 (Diego falando "O meu prato deu 13 euros e o dela deu 12", transcrição automática não ouvida por ninguém). O cardápio fotografado (IMG_3069) mostra **frango com purê a 12,50 €** e **o corte do açougueiro com molho de pimenta verde a 13,50 €**, ou seja, o Diego arredondou para baixo. Se o Diego quiser comida depois, usar os valores do cardápio, não os da fala.
- Gancho alternativo (IMG_2793, alguém subindo a escada do Trocadéro): tremor de 3 a 8 px por quadro, descartado.
- Jardim de Luxemburgo (fechado no dia).
- Obelisco da Concórdia (IMG_2906 e IMG_2907, tremor alto).

## Pendências

1. **Música:** o Diego coloca no Edits (CLAUDE.md, 12). A entrega leva só a faixa muda.
2. **Notre-Dame:** reconfirmar a entrada gratuita no site oficial da diocese (`notredamedeparis.fr`) antes de postar, pois uma página do site de reservas contradiz as demais (tabela acima).
3. **Quem aparece:** além do Diego no gancho, a Marina aparece nas Tulherias e no Pátio do Louvre; pessoas desconhecidas aparecem ao fundo em planos abertos, sem rosto em destaque.
