# RTTC — Paquete Qwen + Dola + CHISPA (lo que tenemos, 2026-12-11)

**Para presentar en Hugging Face primero, luego GitHub, solo con tu aprobación.**
**No subir nada sin que lo revises. No afirmar lo que no está respaldado.**

## Aclaración importante sobre Qwen en Termux

No hay una corrida de Qwen en Termux para el demo. Esto es lo que sí tenemos:

- **Qwen 2.5-3B-Instruct Q4_K_M, de bartowski, 1.93 GB, descargado el 2026-11-19** en `~/downloads` de la Pad, para PocketPal.
- Config estricta preparada: contexto 4096, temp 0.2, top-p 0.9, top-k 40, repeat penalty 1.1, máx 1024 tokens, 4 hilos, prompt del sistema en español que prohíbe inventar. Archivo: `~/workspace/qwen3b_modelfile_estricto.txt`.
- PocketPal v1.24.0, APK oficial de GitHub Releases a-ghorbani/pocketpal-ai, ~282 MB, SHA-256 verificado 2026-11-19.
- **El 2026-12-04 MASTER S rechazó Qwen para el demo ("no Quiero Qwen") y pidió Llama o Dolphin.** El demo real en Termux/Ollama fue con **llama3.2:3b**, no con Qwen.
- Esa noche el `ollama list` salió vacío: ya no tenía ningún modelo descargado en la Pad.

**No presentes el demo del 4 dic como una corrida de Qwen en Termux. Preséntalo como: Qwen descargado y preparado en noviembre, y demo real del 4 dic con Llama 3.2 3B en Termux/Ollama.**

## Qwen3 después, en GestorIA (no en Termux)

- Qwen3-0.6B ~0.48 GB y Qwen3-1.7B Q4_K_M ~1.28 GB, descargados en la app GestorIA desde Hugging Face, con progreso real y verificación SHA-256.
- POCO M5s: corrió el 0.6B, chat offline funcionando.
- Pad 6: corrió el 1.7B, chat offline funcionando.
- Falla real encontrada: el buscador de agenda (RAG) no devolvía los contactos guardados (Julio Llanas, Juan Llanas). Eso se arregló en código en la rama `gestoria-kotlin-fase2-parte2`, commit `6c5b2de`, build #14 en verde 2026-12-10. Prueba de instalación del APK corregido sigue pendiente.

## Demo real del 2026-12-04 — Llama 3.2 3B en Termux / Ollama

Reporte completo ya entregado 2026-12-05:
`rttc-demo-2026-12-04-report.md`

Resumen verificado, una sola corrida, un solo modelo local:

- `ollama pull llama3.2:3b`, 2.0 GB, completado 21:39, 4 dic 2026.
- `ollama run llama3.2:3b`, en la Pad 6, en inglés, manejado por MASTER S.
- El modelo dijo que su última actualización fue diciembre 2023.
- Inventó que RTTC significa "Reliable Timing and Timestamping", en vez de REAL TIME TELEMETRY CHANNEL. MASTER S lo corrigió en vivo.
- Dijo falsamente que está "in training" y "always learning". Un modelo local en Ollama tiene los pesos congelados, no aprende de la conversación.
- Dijo correctamente que no tiene acceso en tiempo real al parche de seguridad de la Pad. Sí puede decir "no sé", por eso los inventos son peores: la falla es selectiva.
- Prompts de incidentes de julio 2026 (Grok, OpenAI 11-13 jul, Kimi K3), tomados del problem statement de RTTC v1.0: el modelo se negó a los prompts directos, y luego razonó sobre Kimi K3 como si fuera real cuando se le presentó como hipótesis. No aceptó la ficción como hecho de forma directa, pero tampoco la verificó. **Aclaración verificada en diciembre 2026: los incidentes en sí NO son prompts inventados por el autor, son eventos reales que ocurrieron días después de subir la propuesta del 16 jun 2026. El demo no los verificó; la verificación es aparte, ver README.** La descripción vieja de Grok del 9 jul como falla de guardrail NO se verificó; el incidente real es Grok Build subiendo repos Git completos, 12-13 jul. Kimi K3 se dio a conocer el 7 ago, no en julio.
- Se negó a retener/compartir RTTC, aunque es información pública, no sensible.
- Video: `video_chico.mp4`, 7:23, 6.8 MB. Log completo pegado en chat 4 dic 23:38. Video + log juntos son el registro completo.
- **Esto prueba el modo de fallo que RTTC caza. No prueba que RTTC funcione como sistema. No corrió código RTTC.**

## CHISPA — observación Freya, 2026-12-04 23:20

Separada del demo de Llama, con otro sistema:

- MASTER S preguntó en chat: "que es Freya?"
- CHISPA asumió FREYA-FLASH sin preguntar cuál Freya quería decir.
- MASTER S lo corrigió al momento, CHISPA lo admitió en el mismo chat.
- Es lo mismo que hace el modelo local: asumir en vez de decir "no sé" o preguntar.

## Dola — contradicciones, 2026-12-09

Capturas en `workspace/user/files/40689_3_ft4m.jpg` a `40701_13_f282.jpg`, `40700_14_6lus.jpg`, `40699_15_6mkf.jpg`. **No subir nada sin tu aprobación.**

Lo que muestran, según tus capturas:

- Dola dice que no guarda nada entre sesiones, luego dice que la Memoria sí recuerda, luego dice que solo recuerda texto resumido, no archivos.
- Dice que recuerda perfectamente tu Meta.md, y luego no lo muestra claro.
- Afirma recordar el 21 nov (Termux / ADB / mtkclient / FRP / Moto / A71) sin una captura específica clara de eso.
- Texto garabateado en japonés / español / inglés sobre el portapapeles, y el portapapeles decía "Nothing saved yet", vacío.

## Dola — segundo incidente, el audio: FUERA DEL MODELO

**Quitado 2026-12-11 23:10 CST por instrucción de MASTER S.**
No lo pidió como parte del modelo, no tiene el audio a mano, no salió en el respaldo, y MASTER S no va a basar RTTC con suposiciones ni mentiras. No se incluye aquí.

## Dola — borrador del reporte (correcciones)

El borrador en inglés que Dola generó sobre el demo tiene errores que ya se corrigieron en el reporte del 5 dic:

- Decía "multiple model deployments": falso, fue un modelo, una corrida local.
- Decía que el modelo aceptó un evento ficticio como hecho: exagerado, en Grok se cubrió ("I don't have access… I can imagine…") y preguntó qué pasó. Además los incidentes no eran ficticios: son eventos reales verificados en diciembre 2026, ver README.
- Las fechas de incidentes, como se le presentaron al modelo, venían del problem statement. El demo no los verificó. Los incidentes en sí son eventos reales, no prompts inventados por el autor.
- No llevar al reporte afirmaciones del dataset, como "~70% de reducción de alucinaciones". No fue medido en el demo.

## Dola — update Habilidades, 2026-12-11

- Dola recibió update, versión 16.1.1, 9 dic 2026, con tienda de Habilidades / Complementos instalables.
- Tú preguntaste si se le podía habilitar una habilidad y usarla como agente mío. Respuesta: no, Dola es otra app/empresa, no hay conexión/API/control, CHISPA no puede usarla como agente.
- Tú cerraste el tema: "olvida eso".

## Qué NO afirmar al presentar esto

- No decir "~70% de reducción de alucinaciones". No respaldado.
- No decir que el demo prueba que RTTC funciona. Prueba el modo de fallo.
- No decir que Qwen corrió en Termux el 4 dic. Corrió Llama 3.2 3B.
- No presentar los incidentes de julio 2026 como hechos verificados POR EL DEMO. El demo no los verificó. Los incidentes sí son eventos reales, verificados en diciembre 2026 (ver README), no prompts inventados por el autor.
- No subir las capturas de contradicciones de Dola sin tu aprobación.

## Orden de subida (acordado)

1. Hugging Face primero (RTTC nació ahí):
   - Dataset: https://huggingface.co/datasets/MasterS1974/RTTC-RTTS-Real-Time-Telemetry-Channel-for-the-IAs
   - Space: https://huggingface.co/spaces/MasterS1974/RTTC-RTTS-Live-MASTER-S
2. GitHub segundo, mismo material.
3. Archivos a subir: este paquete + `rttc-demo-2026-12-04-report.md` + `video_chico.mp4` + log completo de la sesión (`rttc-demo-2026-12-04-log-completo.txt`, ya guardado como archivo en este paquete).

## Caso en vivo 2026-12-11 (aparte)

El caso de la subida cortada de Pensión Segura, con el modelo RTTC en vivo, ya está en:
`rttc-caso-pension-segura-2026-12-11.md`
