# 📻 RADIO MAMÁ CO — versión CON anuncios (AdMob)
*Developed By Ashleidy Archbold*

Reproductor de radio colombiana hecho con **Python + Flet 1.0.3** (audio con `flet-video`/libmpv).
Se conecta directo a la URL del stream, sin WebView ni anuncios propios.




## Audio con pantalla apagada (Android)
- Al reproducir aparece una notificación con **Pausar / Detener**; es un servicio en primer plano
  que evita que Android cierre la app al salir o apagar la pantalla.
- Acepta el permiso de notificaciones la primera vez.
- Ajustes del celular → Apps → RADIO MAMÁ CO → Batería → **Sin restricciones**
  (en Samsung: "Nunca en suspensión"). Sin esto, algunos fabricantes duermen la app igual.
- Si la señal se pierde, la app reintenta sin límite (cada 5-30 s) hasta que pulses Detener.

## Navegación
Inicio → toca **Olímpica** o **RCN** → pantalla de ciudades con flecha **Volver**, botón
"Volver al inicio" y mini reproductor. El botón/gesto Atrás de Android también vuelve.

## Cómo agregar los logos (íconos) de las emisoras
Ya vienen incluidos los de Bésame, Olímpica, RCN, Caracol, Blu, Radio Ciencia 21 y Third Rock (PNG cuadrados de 512×512).
Faltan **Salsa y Charanga** y **Mi Vallenatísima** (mientras tanto muestran su emoji).

1. Consigue el logo de la emisora (PNG cuadrado, ideal 512×512; si es alargado, centralo sobre un cuadrado blanco).
2. Guárdalo en `assets/logos/` con **exactamente** este nombre:

| Emisora | Archivo |
|---|---|
| Bésame | `besame.png` |
| Olímpica Stereo | `olimpica.png` |
| RCN | `rcn.png` |
| Caracol Radio | `caracol.png` |
| Blu Radio | `blu.png` |
| Salsa y Charanga | `salsa_y_charanga.png` |
| Mi Vallenatísima | `mi_vallenatisima.png` |
| Radio Ciencia 21 | `ciencia21.png` |
| NASA Third Rock Radio | `nasa_third_rock.png` |

3. Reinicia la app (`python main.py`) o vuelve a compilar el APK. No hay que tocar código: si el archivo existe se usa,
   si no, se muestra el emoji de la emisora. El logo se ve completo (sin recortar) sobre fondo blanco.
4. Opcional, automático: `pip install pillow` y `python scripts\fetch_logos.py` intenta bajarlos de las páginas
   oficiales; revisa cada PNG y reemplaza a mano los que salgan mal.
5. Para una emisora nueva: agrega su entrada en `RADIOS` y en `BRANDS` (`"logo": "logos/mi_emisora.png"`) en `config/radios.py`.


