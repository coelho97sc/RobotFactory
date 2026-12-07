# Registo de versões (simulador, ronda 1)

Cada linha é uma versão do firmware em `08_Firmware`, testada no simulador com várias
"sementes". Uma semente é uma corrida com ruído diferente: motores um pouco diferentes,
sensores, ruído elétrico. "4/4" quer dizer que as 4 caixas foram entregues.
Sem outra indicação, os motores diferem até ±6 %.

| Versão | O que mudou | Resultado |
|---|---|---|
| v0 | Firmware base | Nunca chegava à 1.ª caixa (não alinhava contra ela) |
| v1 | Alinha quando só um microswitch toca; nariz do simulador igual ao CAD | Agarra a 1.ª caixa |
| v2 | Congela a direção em cima dos cruzamentos; deteta cruzamentos em T | Já não sai torto dos cruzamentos |
| v3 | Ao recuar da ranhura não ignora o 1.º cruzamento | Semente 0: 4/4 em 100 s; com 20 sementes só 4/20 |
| v4 | Quando só um microswitch toca, **recua** a roda desse lado (antes empurrava o outro lado e o íman prendia na caixa) | 20/20, mediana 100 s |
| v5 | Ao rodar: abranda ao ver a linha e acaba centrado nela (parava ~10° antes) | 20/20, rotações a ±3° |
| v6 | Distâncias sensor→eixo = 61 mm (igual ao CAD), meia linha (12 mm) somada ao centrar | 20/20 |
| v7 | Mais rápido: seguir 0,60, rodar 0,50, KP 0,015, KD 0,05 | 40/40, mediana **80 s** (era 100 s) |
| teste | Motores muito diferentes (±15 %) | **11/20**: ao rodar o robô foge do cruzamento |
| v8 | "Acerto automático": aprende qual motor é mais fraco enquanto segue a linha | ±15 %: 18/20 |
| v9 | **Encoders** (FIT0458): anda distâncias medidas, trava perto do fim, roda sem fugir do sítio | ±15 %: **20/20** |
| v10 | Passa por cima dos cruzamentos sem parar quando continua a direito | 20/20, ±15 %: 20/20, mediana 82 s |

## Resultado atual (v10, 40 sementes cada)

| Situação | 4/4 | Mediana | Melhor | Pior |
|---|---|---|---|---|
| Normal (motores ±6 %), com encoders | 40/40 | 81,7 s | 77,9 s | 85,4 s |
| Motores ±15 %, com encoders | 40/40 | 81,9 s | 71,4 s | 92,2 s |
| Motores ±15 % e bateria a 7,0 V, com encoders | 40/40 | 81,8 s | 71,5 s | 92,5 s |
| Normal, **sem** encoders | 40/40 | 78,4 s | 75,7 s | 81,4 s |
| Motores ±15 %, **sem** encoders | **34/40** | 78,9 s | 74,8 s | 84,5 s |

Conclusão: sem encoders é ~3 s mais rápido quando os motores são parecidos, mas falha
1 em cada 7 corridas quando são diferentes. Com encoders não falhou nenhuma. Como só conta
a melhor corrida dos 10 minutos, mas uma falha pode custar a prova, **os encoders valem a pena**.

## Experiências que ficaram de fora (por agora)

- Seguir a 0,70 (KP 0,02, KD 0,09): 20/20 com motores ±15 % e ~7 s mais rápido. Fica para
  depois de o robô real funcionar à velocidade normal.
- Travagem mais tardia (`ANDAR_KP` 0,025): poupa ~1 s mas falhou 1 em 20.
