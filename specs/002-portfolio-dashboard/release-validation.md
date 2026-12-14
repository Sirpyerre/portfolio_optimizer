# Evidencia local de la candidata del panel

La verificación del 14 de diciembre de 2026 corresponde al árbol de trabajo sobre `ad737d4`. Una candidata publicable requiere repetir los controles para el SHA aprobado.

| Escenario | Evidencia local |
|-----------|----------------|
| SC-001 y SC-002 | Chromium descargó el ejemplo, cargó y reemplazó el archivo y envió el multipart a la API local. También comprobó el aviso de arranque, el plazo de espera y el bloqueo de solicitudes duplicadas. Sigue pendiente la observación de un evaluador y su medición de tiempo. |
| SC-003 y SC-004 | Chromium comprobó tabla, ceros, conclusiones y estado anterior. Se compararon los bytes del JSON y un lector independiente comprobó identificadores, escapes, exponentes, decimales y ceros del CSV. |
| SC-005 | Recorrido de escritorio a 1280 píxeles y prueba móvil a 320. Se verificó el foco y la activación por teclado de los enlaces con destinos de prueba. Queda pendiente la revisión manual de contraste y lector de pantalla. |
| SC-006 | Chromium comprobó destino de la carga, contenido inerte, ausencia de persistencia y CSP con los gráficos y la API local. Pasaron 78 pruebas de regresión de la API. |
| SC-007 | Quedan pendientes la candidata pública, los destinos reales y la comprobación desde una red externa. |
| SC-008 | 48 pruebas Vitest. Cobertura de líneas por grupo de frontend de 52/52 en integración y 47/48 en validación. Los controles locales de promoción cubren etiqueta, CI, evidencia y digest. El flujo remoto, los reintentos y la reversión siguen pendientes. |

El workflow de CI incorpora escaneo de secretos, escaneo de la imagen y comprobación del usuario de ejecución. La auditoría npm local informó cuatro hallazgos moderados y cero altos o críticos. La imagen local construida declara `65532:65532`. Queda pendiente el informe de escaneo ligado al SHA de publicación. La prueba de privacidad y los enlaces usan activos sintéticos y un destino de repositorio de prueba.

El repositorio local carece de remoto configurado. Para completar la evaluación constitucional de la publicación hacen falta el repositorio y su configuración de reglas, el proyecto Pages, los orígenes HTTPS exactos, la API candidata, los controles en CI y la aprobación formal de la revisión. Véase el [contrato de publicación](contracts/dashboard-release.md).
