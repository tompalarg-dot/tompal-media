# Tompal · Estilo Instagram v2 (desde dic-2026)

Pedido de Tomás: posts e historias que no parezcan "hechos con IA", con fondo real y buena tipografía.

## Reglas de diseño
- **Fondo = escena real a sangre.** La foto ocupa toda la pieza: el producto apoyado en una superficie (piedra, mármol, lino, azulejo, baño, tocador, con luz natural y sombras). **Prohibido:** fondo de color liso y producto recortado pegado encima.
- **El texto va sobre la zona libre de la foto** (pared, cielo, superficie lisa). La foto se genera dejando ~35 % de aire arriba.
- **Tipografías fijas** (en `fonts/`, licencia libre OFL):
  - Títulos: **Fraunces** (serif editorial). La 2.ª línea va en *itálica* color terracota `#9a5a3c`.
  - Flechitas y notas: **Caveat** (letra manuscrita).
  - Etiquetas chicas (kicker, web): **DM Sans** en mayúsculas espaciadas.
  - Color de texto: espresso `#2e211a` sobre fondos claros; crema `#fff8f2` sobre fondos oscuros (`"tono":"claro"`).
- **Flechitas con beneficios:** 2 o 3 notas manuscritas con flecha dibujada a mano que apuntan a partes reales del producto o de la escena (textura, gotero, pad, ingrediente). Notas de 2 a 5 palabras por renglón. Nunca tapan la etiqueta del producto.
- **Historias:** título centrado arriba, notas con flechas, y el llamado a la acción abajo sobre un degradado suave.
- Todo el texto lo pone `render_estilo.py`. **La IA nunca escribe texto en la imagen.**

## Regla absoluta: texto de etiquetas intacto
Ninguna pieza puede salir con la etiqueta de un producto deformada, inventada o ilegible.
1. La escena se genera con la foto real del producto como referencia y pidiendo en el prompt que la etiqueta quede idéntica.
2. `qc_texto.py` lee el envase en la pieza final con OCR y lo compara con las palabras de la etiqueta real (sacadas de la foto real con el mismo OCR). Si falta o cambia una sola palabra clave → **rechazada**.
3. Además, revisión visual con zoom del envase.
4. Rechazada → se regenera (hasta 2 veces). Si sigue mal, se cambia la pieza por otra que pase. Nunca se publica "con un detalle".

```
python3 qc_texto.py pieza.png '[x0,y0,x1,y1]' '["medicube","ZERO PORE PAD","AHA","BHA"]'   # exit 0 = OK, 1 = rechazar
python3 render_estilo.py spec.json salida.png
```
Requisitos: `pip install rapidocr-onnxruntime playwright` y Chrome/Chromium.
