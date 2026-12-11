# Toma de Inventarios

**PWA de Vibras Positivas HM para prestar el servicio de toma de inventarios en negocios: se cuenta con el escáner de la cámara del celular.**
App: https://toma-de-inventarios.netlify.app

## Qué hace
- **Servicio**: presentación del servicio con fotos reales, lo que incluye, cómo trabajamos, **cotizador** (tiempo y valor según tus tarifas) y botón para pedir el servicio por WhatsApp.
- **Tomas**: una toma por negocio (cliente, NIT, dirección, quien recibe, tipo total/parcial/cíclico, zonas, conteo ciego). Se carga el **listado del sistema** del negocio desde un CSV de Excel o pegándolo directo desde Excel (código, descripción, cantidad del sistema, costo).
- **Contar**: **escáner continuo con la cámara** (cada lectura suma 1, 6, 12, 24 u otra cantidad, o pregunta cuántas), pistola lectora Bluetooth/USB o código a mano con Enter, búsqueda por nombre, zonas, primer conteo y **reconteo**, deshacer, pito y vibración en cada lectura. Funciona en Android (lector nativo) y en iPhone (lector ZXing).
- **Resultados**: exactitud del inventario, avance, faltantes y sobrantes en cantidad y valor a costo, diferencia neta, sin contar y códigos que no están en el listado. Filtros, detalle por producto (lecturas por zona y contador), **archivo de Excel (.xlsx) con hoja de inventario y hoja de resumen**, **acta para imprimir o PDF** con firmas, resumen por WhatsApp.
- **Varios celulares**: cada contador comparte su conteo (archivo) y el supervisor lo une en su celular.
- Sección **Hoy** con números animados y alertas, botón **Actualizar**, **español e inglés**, hora real de Colombia, toma de ejemplo, respaldo/restauración, instalable y **sin internet**.

Los datos quedan en el celular (IndexedDB); no se suben a ningún servidor.

## Robot de fotos
`.github/workflows/fotos.yml` baja fotos reales (encabezado y galería del servicio) y arma `og-inventarios.jpg` con la URL de Netlify. Corre al cambiar el script, a mano y el 1.º de cada mes. Sus commits llevan `[skip netlify]` y la app lee las fotos de `raw.githubusercontent.com`, con respaldo a la copia local.

Hecha por **Vibras Positivas HM** · Caucasia, Antioquia · WhatsApp 311 770 0431.
