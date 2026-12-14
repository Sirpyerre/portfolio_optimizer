# Investigación y registros de decisiones de arquitectura

**Fecha** 2026-12-14 · **Estado** Propuesto para revisión del propietario.

## ADR-001 — Panel estático con una isla interactiva

**Decisión** Astro estático para la página y React con TypeScript para el formulario y resultados que comparten estado. Tailwind mediante su integración oficial. Usar elementos HTML nativos para controles y tabla. Incorporar componentes de shadcn/ui solo si una necesidad concreta justifica su código y sus dependencias. Importar de ECharts los gráficos y componentes efectivamente utilizados y cargarlos al presentar resultados. La tabla será la alternativa textual completa, con etiquetas emergentes disponibles también mediante teclado en una leyenda o control equivalente.

**Justificación** Conserva una página estática desplegable por CDN y concentra la coordinación de una solicitud en una sola isla. ECharts permite configurar descripciones y patrones. El teclado, los anuncios y las equivalencias de datos los verifica el panel. **Alternativas** Una SPA completa aporta escaso valor para una sola vista. SSR agrega ejecución y despliegue sin un requisito que lo necesite. [Integración React](https://docs.astro.build/en/guides/integrations-guide/react/) · [Tailwind en Astro](https://docs.astro.build/en/guides/styling/) · [shadcn/ui para Astro](https://ui.shadcn.com/docs/installation/astro) · [Accesibilidad en ECharts](https://echarts.apache.org/handbook/en/best-practices/aria/).

### Versiones candidatas y verificación

Se consultaron versiones publicadas, motores y dependencias de pares con `npm view`. Son candidatas para resolver el árbol durante la implementación. La compatibilidad declarada por los paquetes precede a la instalación limpia y las pruebas del conjunto.

| Componente | Candidato y compatibilidad declarada |
|------------|-------------------------------------|
| Node.js | 24 LTS, candidato 24.24.0. Astro requiere Node >=22.23.4 y Vitest admite 24. |
| Astro y @astrojs/react | 7.5.1 y 7.1.10. La integración admite React 19 y exige pares de tipos y transformador; resolverlos explícitamente. Comprobar también el par de Markdown de Astro. |
| React y React DOM | 19.3.1 ambos. Mantener sus tipos en la rama 19 y verificar con TypeScript estricto. |
| TypeScript | 7.0.2 es la versión estable observada. La selección final depende del soporte de `astro check` y de los tipos del proyecto. |
| Tailwind y @tailwindcss/vite | 4.3.5 ambos. El plugin declara Vite 5.2, 6, 7 u 8. Confirmar que el Vite resuelto por Astro también satisface Vitest. |
| Apache ECharts | 6.1.0. Incluye el parche de CVE-2026-45249. |
| Vitest y @vitest/coverage-v8 | 5.1.2 ambos. Resolver su par de navegador y el entorno DOM conforme a los metadatos. |
| Testing Library y Playwright | @testing-library/react 16.3.3 con React 19 y @testing-library/dom 10. @playwright/test 1.66.0 requiere Node >=20. |

[Node 24 LTS](https://nodejs.org/en/blog/release/v24.24.0) · [Requisitos de Astro](https://docs.astro.build/en/install-and-setup/) · [Vitest](https://vitest.dev/guide/) · [Playwright](https://playwright.dev/docs/intro).

Se revisaron los avisos de Astro, el aviso de React Server Components (la arquitectura estática no usa ese subsistema) y el aviso de ECharts sobre tooltips. Renderizar tooltips sin HTML, comprobar que el árbol no incorpore paquetes RSC y auditar dependencias directas y transitivas, incluidas las de compilación. Fijar Node, npm y las versiones compatibles verificadas, generar `frontend/package-lock.json`, usar `npm ci` y comprobar compilación, tipos, tests y escaneo en Linux. Resolver paquetes auxiliares de chequeo, tipos, DOM, navegador y lint antes de congelar el lock. [Avisos de Astro](https://github.com/withastro/astro/security/advisories) · [Aviso de React](https://react.dev/blog/2025/12/11/denial-of-service-and-source-code-exposure-in-react-server-components) · [Aviso de ECharts](https://github.com/advisories/GHSA-fgmj-fm8m-jvvx) · [npm audit](https://docs.npmjs.com/cli/commands/npm-audit).

### Verificación del MVP

El proyecto fija Node 24.24.0 en CI y las versiones directas en `frontend/package.json`, con el árbol reproducible en `frontend/package-lock.json`. El MVP usa TypeScript 6 para la compilación y el chequeo explícito de tipos Node 24 en Linux. Se ejecutó la auditoría del árbol con `npm audit --audit-level=high`. No reportó hallazgos altos ni críticos; reportó cuatro entradas moderadas en la cadena de compilación Astro, SVGO y selectores CSS. El panel consume los CSV como datos y no incorpora SVG ni CSS del usuario en la compilación. La revisión humana formal de las decisiones y la reevaluación del árbol en la revisión candidata quedan pendientes antes de publicar.

## ADR-002 — Servicio numérico existente y contrato de pesos

**Decisión** Mantener Python y `uv.lock` del backend, el transporte FastAPI/Pydantic/Uvicorn, el parser CSV existente, NumPy, las estructuras dispersas de SciPy y Clarabel. El cliente usa el OpenAPI vigente. Los detalles numéricos y la comparación con SLSQP constan en [metodología](methodology.md).

**Justificación** La decisión cónica ya cubre la certificación de factibilidad y optimalidad. El panel necesita consumir la asignación validada. **Alternativas** SLSQP requeriría certificación adicional y un tratamiento de riesgo cero. Pandas aumentaría dependencias y exigiría preservar cada regla del parser, incluidos encabezados repetidos y ausencias. Cambiar el contrato para agregar métricas internas requiere una especificación aprobada. [Decisiones del backend D-01–D-03](../001-portfolio-optimization-api/research.md).

## ADR-003 — Artefacto estático verificable y API independiente

**Decisión** Usar Cloudflare Pages Direct Upload para el panel. GitHub Actions construirá una sola vez la revisión de la etiqueta aprobada, verificará esa compilación en una candidata HTTPS y subirá los mismos archivos a producción por Wrangler. La definición y las pruebas del control están en el [contrato de publicación](contracts/dashboard-release.md). Fijar la versión de Wrangler en la implementación después de verificar soporte de Node, versión estable y avisos. El proyecto Pages no tendrá integración que publique cambios de rama por su cuenta.

**Justificación** Pages permite cargar archivos precompilados y distinguir despliegues de vista previa y producción. Render Static Site permite desplegar por SHA con los despliegues automáticos desactivados, pero construye desde Git. Se elige Pages para reutilizar los mismos archivos de la candidata sin una segunda compilación. Una publicación por cambios de rama, aun condicionada a CI, omite el disparador por etiqueta y la verificación de la candidata requeridos. [Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [Direct Upload con CI](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/) · [Despliegues en Render](https://render.com/docs/deploys).

**Aprobación** La creación de una etiqueta protegida `dashboard-v*` por el responsable autorizado constituye la aprobación de esa revisión. Configurar reglas de repositorio que restringen la creación al responsable de publicaciones e impiden mover o eliminar etiquetas, con reglas separadas para que el permiso de creación no habilite mutaciones. El flujo depende de sus controles técnicos y de la validación HTTPS, sin aprobación manual adicional de cada ejecución. [Reglas de GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

**API** Render Web Service Docker Free sigue como candidato para la evaluación. Render documenta 0,1 CPU, 512 MB, suspensión a los 15 minutos y arranque cercano a un minuto. Confirmar capacidad y arranque con la imagen real. Si falla el presupuesto o el flujo de ejemplo, usar la API Cloud Run ya documentada si satisface la validación. El workflow del panel consume una API publicada y compatible sin desplegarla. [Planes de Render](https://render.com/docs/compute-plans) · [Límites Free](https://render.com/docs/free).
