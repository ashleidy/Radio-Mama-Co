# RADIO MAMÁ CO
### Aplicación móvil de radiodifusión colombiana

**Desarrolladora:** Ashleidy Archbold  
**Tecnologías:** Python, Flet 1.0.3, Flet Video y libmpv  
**Plataforma:** Android  
**Monetización:** Google AdMob

## 1. Descripción del proyecto

RADIO MAMÁ CO es una aplicación móvil desarrollada en Python mediante el framework Flet, orientada a la reproducción y consulta de emisoras de radio colombianas. La aplicación permite acceder a diferentes señales de radiodifusión a través de sus respectivas transmisiones de audio en línea.

El sistema establece conexiones directas con las URL de transmisión de las emisoras, utilizando libmpv como motor de reproducción multimedia, sin depender de WebView para la reproducción del contenido.

## 2. Tecnologías utilizadas

- **Python:** lenguaje principal de desarrollo.
- **Flet 1.0.3:** framework para la construcción de la interfaz de usuario.
- **Flet Video / libmpv:** componentes y motor de reproducción de audio.
- **Google AdMob:** integración de publicidad para el modelo de monetización.
- **Android:** plataforma de implementación de la aplicación.
- **PNG:** formato utilizado para los recursos gráficos e identificadores visuales de las emisoras.

## 3. Funcionalidades principales

### 3.1. Reproducción de emisoras en línea
- Conexión directa con las transmisiones de audio de las emisoras.
- Organización de las emisoras por categorías y ciudades, según la estructura de navegación.
- Interfaz de reproducción con controles de navegación y acceso al reproductor en miniatura.
- Gestión de reconexiones automáticas cuando se interrumpe la señal de transmisión.

### 3.2. Reproducción en segundo plano
La aplicación incorpora mecanismos para mantener la reproducción de audio cuando el usuario sale de la aplicación o bloquea la pantalla del dispositivo.

Entre sus características se encuentran:
- Servicio de reproducción en primer plano en Android.
- Notificación persistente con controles de pausa y detención.
- Compatibilidad con los permisos de notificaciones de Android.
- Configuración para mejorar la continuidad de reproducción en dispositivos con restricciones de batería.

### 3.3. Navegación e interfaz
La aplicación dispone de una estructura de navegación que permite:
- Acceder a las emisoras desde la pantalla principal.
- Consultar las opciones disponibles dentro de cada categoría.
- Regresar a las pantallas anteriores mediante controles de navegación.
- Mantener disponible un reproductor en miniatura durante la navegación.
- Utilizar los mecanismos de navegación del sistema operativo Android.

### 3.4. Identidad visual de las emisoras
La interfaz utiliza recursos gráficos individuales para identificar las estaciones de radio. Los logotipos se almacenan localmente en formato PNG y se cargan dinámicamente según la configuración de cada emisora.

Actualmente, se dispone de recursos gráficos para las siguientes estaciones:

- Bésame.
- Olímpica Stereo.
- RCN Radio.
- Caracol Radio.
- Blu Radio.
- Radio Ciencia 21.
- NASA Third Rock Radio.

La arquitectura permite incorporar nuevos logotipos sin modificar la lógica principal de reproducción.

## 4. Arquitectura y mantenimiento

La configuración de las emisoras y sus respectivos recursos gráficos se encuentra separada de la lógica principal de la aplicación.

La incorporación de nuevas estaciones requiere actualizar el registro de emisoras (`RADIOS`) y la configuración de marcas (`BRANDS`) en el módulo `config/radios.py`.

Los recursos gráficos se organizan en el directorio `assets/logos/`, utilizando nombres de archivo definidos en la configuración.

Esta estructura facilita el mantenimiento, la ampliación del catálogo de emisoras y la reutilización de componentes.

## 5. Gestión de interrupciones de audio

Se implementó un mecanismo de reconexión automática que permite intentar restablecer la transmisión cuando se presentan interrupciones de conectividad.

Los intentos se realizan mediante intervalos progresivos de entre 5 y 30 segundos, hasta que se restablece la señal o el usuario detiene manualmente la reproducción.

## 6. Estado y proyección del proyecto

El proyecto contempla la ampliación progresiva del catálogo de emisoras, la incorporación de nuevos recursos gráficos y el fortalecimiento de la experiencia de reproducción en dispositivos Android.

**RADIO MAMÁ CO representa una implementación de desarrollo de aplicaciones móviles con Python, integración multimedia, consumo de transmisiones de audio en línea y adaptación de servicios de reproducción a las características del sistema operativo Android.**
