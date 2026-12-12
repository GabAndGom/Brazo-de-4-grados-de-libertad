# Versiones

El historial completo está en GitHub: [commits](https://github.com/GabAndGom/Brazo-de-4-grados-de-libertad/commits/main)
y [pull requests](https://github.com/GabAndGom/Brazo-de-4-grados-de-libertad/pulls?q=is%3Apr). La página lo muestra
en la sección **Versiones** (merges revisados y últimos commits).

## Cómo se trabaja

1. Cada cambio grande va en una rama propia: `feature/<tema>` (por ejemplo `feature/planos-v2-kaizen`).
2. Se abre un pull request hacia `main` con qué cambia y cómo se probó.
3. Otro integrante lo revisa; con la aprobación se hace el merge.
4. Cada push a `main` vuelve a publicar la página (Cloudflare Pages y GitHub Pages).

Los cambios pequeños (un PDF corregido, una foto) pueden subirse directo a `main`.
