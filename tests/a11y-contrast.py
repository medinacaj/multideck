#!/usr/bin/env python3
"""MultiDeck: contraste de texto (WCAG 1.4.3), contraste del foco (1.4.11) y zoom 200 %.

Prueba automatizada y parcial de #12: no sustituye la revisión con lectores de
pantalla ni dispositivos reales. Requiere el servidor estático en BASE.
"""
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
VIEWS = ("inicio", "bandeja", "calendario", "analitica")

# Mide cada texto visible frente a su fondo efectivo (mezclando fondos con
# transparencia). Devuelve los fallos y cuántos textos se midieron.
CONTRAST_JS = """() => {
  const parse = (c) => {
    let m = c.match(/rgba?\\(([^)]+)\\)/);
    if (m) { const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = c.match(/color\\(srgb ([^)]+)\\)/);
    if (m) { const p = m[1].split(/[ /]+/).filter(Boolean).map(Number); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1]; }
    return null;
  };
  const blend = (top, bottom) => [0, 1, 2].map((i) => top[i] * top[3] + bottom[i] * (1 - top[3])).concat(1);
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const backgroundOf = (el) => {
    const layers = [];
    for (let n = el; n; n = n.parentElement) {
      const c = parse(getComputedStyle(n).backgroundColor);
      if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; }
    }
    let bg = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) bg = blend(layers[i], bg);
    return bg;
  };
  const failures = [];
  let measured = 0;
  const seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const el = node.parentElement;
    if (!node.textContent.trim() || !el || seen.has(el)) continue;
    seen.add(el);
    const box = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (box.width < 2 || box.height < 2 || cs.visibility === 'hidden' || Number(cs.opacity) === 0) continue;
    if (el.closest('[hidden], .sr-only, [aria-hidden="true"], button:disabled')) continue;
    const fg = parse(cs.color);
    if (!fg) continue;
    const bg = backgroundOf(el);
    const r = ratio(blend(fg, bg), bg);
    const size = parseFloat(cs.fontSize);
    const large = size >= 24 || (Number(cs.fontWeight) >= 700 && size >= 18.66);
    measured++;
    if (r < (large ? 3 : 4.5)) failures.push({ text: node.textContent.trim().slice(0, 40), tag: el.tagName, cls: String(el.className), ratio: +r.toFixed(2) });
  }
  return { measured, failures };
}"""

# Contraste del indicador de foco frente al fondo del elemento enfocado.
FOCUS_JS = """() => {
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const cs = getComputedStyle(el);
  const parse = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  let bg = null;
  for (let n = el.parentElement; n && !bg; n = n.parentElement) { const c = parse(getComputedStyle(n).backgroundColor); if (c && c[3] >= 1) bg = c; }
  bg = bg || [255, 255, 255, 1];
  const width = parseFloat(cs.outlineWidth) || 0;
  const color = parse(cs.outlineColor);
  if (cs.outlineStyle === 'none' || width < 2 || !color) return { id: el.id || el.className, ok: false, reason: 'sin contorno de foco' };
  const x = lum(color), y = lum(bg);
  const r = (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  return { id: el.id || String(el.className).slice(0, 30), ok: r >= 3, ratio: +r.toFixed(2) };
}"""


def check_contrast(page, label, total):
    result = page.evaluate(CONTRAST_JS)
    assert result["measured"] > 10, (label, "se midieron muy pocos textos", result["measured"])
    assert not result["failures"], (label, "contraste insuficiente", result["failures"][:5])
    total[0] += result["measured"]


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    total = [0]

    # 1. Cuatro vistas en escritorio, móvil y 640×400 (zoom 200 % de 1280×800).
    for width, height in ((1280, 800), (390, 844), (640, 400)):
        context = browser.new_context(viewport={"width": width, "height": height})
        page = context.new_page()
        page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
        for view in VIEWS:
            page.locator(f"a[data-view='{view}']").click()
            page.locator("#view-" + view).wait_for(state="visible")
            check_contrast(page, (view, width), total)
            overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            assert overflow <= 2, ("desbordamiento horizontal", view, width, overflow)
            assert page.locator(f"a[data-view='{view}']").is_visible(), ("navegación oculta", view, width)
        context.close()

    # 2. Estados con colores propios: diálogos, errores, avisos y conversación abierta.
    context = browser.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    page.goto(BASE, wait_until="domcontentloaded")
    page.locator("#brand-add").click()
    page.locator("#form-brand button[type='submit']").click()
    assert page.locator("#brand-name-error").inner_text().strip(), "se esperaba un error de validación"
    check_contrast(page, "diálogo de marca con error", total)
    page.keyboard.press("Escape")
    page.locator("#brand-toggle-all").click()
    page.locator("#brand-toggle-all").click()
    page.locator(".column [data-action='remove']").first.click()
    assert page.locator(".toast").first.is_visible(), "se esperaba un aviso"
    check_contrast(page, "aviso (toast)", total)
    page.locator("a[data-view='bandeja']").click()
    page.locator("[data-open]").first.click()
    page.locator(".thread").wait_for(state="visible")
    check_contrast(page, "conversación abierta", total)
    page.locator("a[data-view='calendario']").click()
    page.locator("#cmp-text").fill("")
    page.locator("#composer button[type='submit']").click()
    assert page.locator("#cmp-text-error").inner_text().strip(), "se esperaba un error del editor"
    check_contrast(page, "editor con errores", total)

    # 3. Control negativo: la medición detecta un texto ilegible a propósito.
    page.evaluate("""() => { const d = document.createElement('p'); d.id = 'contraste-negativo';
      d.textContent = 'texto de control con bajo contraste'; d.style.cssText = 'color:#C8C0B4;font-size:14px';
      document.querySelector('#main').prepend(d); }""")
    negative = page.evaluate(CONTRAST_JS)["failures"]
    assert any(f["text"].startswith("texto de control") for f in negative), "la prueba no detecta bajo contraste"
    context.close()

    # 4. Indicador de foco visible y con contraste ≥ 3:1 en los primeros 40 elementos.
    context = browser.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    page.goto(BASE, wait_until="domcontentloaded")
    focus_checked = 0
    for _ in range(40):
        page.keyboard.press("Tab")
        info = page.evaluate(FOCUS_JS)
        if info is None:
            continue
        assert info["ok"], ("foco sin contraste suficiente", info)
        focus_checked += 1
    assert focus_checked >= 30, ("muy pocos elementos con foco", focus_checked)
    context.close()

    print(f"MultiDeck: contraste de {total[0]} textos (4 vistas × 3 tamaños + 4 estados), "
          f"foco en {focus_checked} elementos y zoom 200 % verificados")
    browser.close()
