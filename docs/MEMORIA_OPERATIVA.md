# MultiDeck — memoria operativa vigente

**Última actualización:** 2026-11-28. **Fuente única de continuidad:** este repositorio (ver [`AGENTS.md`](../AGENTS.md), sección «Memoria y continuidad obligatorias»). El historial anterior queda en Git y en la bitácora; no es una instrucción activa.

## Orden para continuar

1. Leer este archivo, [DECISIONES.md](DECISIONES.md) y [CRITERIOS_FUNCIONALIDAD_REAL_Y_FIXTURES.md](CRITERIOS_FUNCIONALIDAD_REAL_Y_FIXTURES.md).
2. Contrastar con GitHub **en vivo**: rama predeterminada y su SHA, PR e issues abiertos, CI del último SHA. [ESTADO_GITHUB_AUTO.md](ESTADO_GITHUB_AUTO.md) es una instantánea que puede estar desactualizada.
3. Distinguir código fusionado, CI aprobada y despliegue verificado; no inventar pruebas ni porcentajes.
4. Ejecutar la **siguiente acción** registrada abajo o el bloqueo vigente. No reiniciar ni duplicar trabajo existente.
5. Al terminar: actualizar «Estado vigente» y «Siguiente acción», y añadir una entrada a la bitácora, en la misma rama/PR del cambio.

## Estado vigente (verificado 2026-11-28)

| Aspecto | Estado | Evidencia |
|---|---|---|
| Rama predeterminada | `claude/intelligent-cray-7r5z52` en `5e9e9b6` (incluye #17 y #18) | `git log`, 2026-11-28 |
| Producto | **DEMO v1** completa: Inicio (columnas), Bandeja, Calendario con editor, Analítica, marcas con Todo/Nada | PR #11, [AUDITORIA-2026-11-15.md](AUDITORIA-2026-11-15.md) |
| Publicación | GitHub Pages desde la raíz: <https://medinacaj.github.io/multideck/> | Pages run 43725975181 (PR #9). **No verificada en vivo** el 2026-11-28: el entorno del agente no accede a `github.io` |
| Último cambio de app | `ea0ea6f` (PR #11, 2026-11-16) | `git log -- js css index.html` |
| CI en rama predeterminada | Browser QA (incluye contraste y zoom): éxito, run 46178678458 (`5e9e9b6`). Integridad local: éxito, run 44596175854 (`0efc1b9`) | GitHub Actions |
| Accesibilidad automatizada (#12) | Contraste de texto ≥ 4,5:1 / 3:1, foco ≥ 3:1 y zoom 200 % sin desbordamiento: **sin fallos** en Chromium. Pendiente la parte manual (lectores de pantalla, dispositivos reales) | `tests/a11y-contrast.py`, PR #18 (`5e9e9b6`) |
| Fase operativa (#13) | **No iniciada**; bloqueada por autorizaciones del propietario | Issue #13 |

## Cambios pendientes y trabajo abierto

- **Issue #13** [P0]: gestor social operativo con backend real. Bloqueo externo: elegir plataformas/API oficiales, credenciales de desarrollador, dominio y hosting. Sin esa autorización **no se implementan integraciones**.
- **Issue #12**: la parte automatizable de contraste y zoom ya está cubierta. Sigue pendiente, a cargo del propietario o de una persona con los dispositivos: lectores de pantalla (VoiceOver/NVDA), Safari en iPhone y Android con zoom real, decisión de licencia (no existe `LICENSE`) y protección de la rama predeterminada (`protected:false`).
- **Ramas de PR ya cerrados**, conservadas sin borrar: `feat/redirect-raiz` (#4), `feat/app-en-raiz` (#5, sustituido por #9), `governance/legal-tech-review-20261018` (#1), `chore/multi-ai-handoff-2026-10` (#2), `codex/*` (#7–#11), `chore/project-memory-sync-20261119` (#14), `docs/decentralized-continuity-20261120` (#15), `docs/readme-continuidad-20261121` (#16, cerrado como sustituido por #17), `docs/memoria-continuidad-20261128` (#17), `test/a11y-contraste-zoom-20261128` (#18). Borrarlas requiere autorización del propietario.
- **Decisión pendiente:** renombrar la rama predeterminada (ver DECISIONES.md, «Hecho vigente»).

## Siguiente acción

1. **Propietario (bloquea #13):** indicar qué plataformas/API sociales, hosting y dominio se autorizan. Con esa respuesta, el agente redacta el ADR/contrato de la fase operativa antes de escribir código.
2. **Propietario o persona con dispositivos (#12, manual):** VoiceOver en iPhone, NVDA en Windows y navegador en Android con zoom real.
3. **Propietario (#12, decisiones):** licencia, protección de la rama predeterminada y su nombre.

**No queda trabajo autónomo de agente** hasta recibir alguna de esas respuestas. Un agente nuevo no debe abrir otra auditoría genérica (ver CRITERIOS, «No rehacer por reflejo»).

## Bitácora de sesiones

Formato obligatorio, una entrada por tarea y la más reciente arriba: **fecha · agente · tarea · rama/PR/SHA · pruebas (comando → resultado, entorno) · bloqueos · siguiente acción.**

- **2026-11-28 · Claude Code · Reanudación en nuevo chat:** contraste con GitHub en vivo: 0 PR abiertos, issues abiertos solo #12 y #13, rama predeterminada `claude/intelligent-cray-7r5z52` en `ead8348` (sin diferencias de contenido con la rama de trabajo `claude/multideck-resume-mpiuf0`). Sin cambios de código; pruebas NO EJECUTADAS (no hubo cambios). La memoria coincide con el estado real. Bloqueo: autorizaciones del propietario (#13) y parte manual de #12. Siguiente acción: la indicada arriba.
- **2026-11-28 · Claude Code · Verificación tras fusionar #18:** browser QA en éxito en la rama predeterminada (`5e9e9b6`, run 46178678458). Memoria actualizada en `docs/memoria-postmerge-18`. Siguiente acción: esperar las decisiones del propietario.
- **2026-11-28 · Claude Code · Contraste, foco y zoom 200 % (parte automatizable de #12)**
  - **Antes de empezar:** con autorización del propietario («De acuerdo, continúa») se fusionó #17 (`e514c3c`) y se cerró #16 como sustituido.
  - **Cambio:** nueva prueba `tests/a11y-contrast.py`, añadida al workflow `browser-qa.yml`. Mide el contraste de todos los textos visibles en las cuatro vistas a 1280×800, 390×844 y 640×400 (zoom 200 %), además de cuatro estados con colores propios: diálogo con error, aviso, conversación abierta y editor con errores. Incluye un control negativo y el contraste del foco en 40 tabulaciones. Rama `test/a11y-contraste-zoom-20261128`, PR #18, base `f4fe8b0`.
  - **Pruebas:** contenedor Linux, Python 3.13, Chromium 1243, mismo envoltorio de `executable_path` que en la entrada anterior.
    - `python3 tests/a11y-contrast.py` → éxito: 3410 textos sin fallos (contraste mínimo medido 5,34:1, en `.sidebar__note`), 40 focos ≥ 3:1, sin desbordamiento a 640 px, control negativo detectado.
    - `python3 tests/browser-qa.py` → éxito.
    - `node --test tests/*.test.cjs` → 5/5.
    - `test_project_memory` → 2/2.
  - **CI en GitHub (PR #18, `b50a0fe`):** browser QA con la nueva prueba en éxito (run 46178161086) e integridad local en éxito (run 46178161127).
  - **Bloqueos:** #13 (autorizaciones del propietario) y la parte manual de #12.
  - **Siguiente acción:** la indicada en «Siguiente acción».

- **2026-11-28 · Claude Code · Memoria y continuidad permanentes**
  - **Cambio:** obligaciones en `AGENTS.md`; registro fechado en `DECISIONES.md`; reestructuración de esta memoria; sección de continuidad en `README.md`. Rama `docs/memoria-continuidad-20261128`, PR #17, base `cb15e66`.
  - **Pruebas:** contenedor Linux, Node 22, Python 3.13, Chromium 1243.
    - `node --check js/store.js && node --check js/app.js` → OK.
    - `node --test tests/*.test.cjs` → 5/5.
    - `python3 -m unittest discover -s tests -p 'test_project_memory.py'` → 2/2.
    - `python3 tests/browser-qa.py` con servidor local en el puerto 8765 → éxito. Se ejecutó con un envoltorio que fija `executable_path` al Chromium local, porque Playwright Python 1.56.0 espera otra compilación del navegador; el archivo de prueba no se modificó.
  - **No probado:** la URL publicada.
  - **Bloqueos:** #13 (autorizaciones) y #12 (acciones manuales del propietario).
  - **Siguiente acción:** la indicada arriba.
- **2026-11-20 · (PR #15) · Migración de la continuidad al repositorio del producto:** ver PR #15.
- **2026-11-15/16 · ChatGPT/Codex · Cierre de DEMO v1:** PR #7–#11, auditoría y QA Node/Chromium. Ver [AUDITORIA-2026-11-15.md](AUDITORIA-2026-11-15.md).
- **2026-10-17/19 · Claude Code · Creación de MultiDeck 2.0 y publicación:** commit `4bbdd0e`; Pages activado por el propietario; servida desde la raíz (#4, luego #9).

## Independencia

Ningún paso requiere consultar, sincronizar o actualizar un repositorio central de coordinación. Las decisiones explícitas posteriores del propietario prevalecen y se documentan en DECISIONES.md. Las acciones automáticas solo actualizan `ESTADO_GITHUB_AUTO.md`; no sobrescriben esta memoria ni inventan estados de producción.
