import asyncio
import inspect
import random
import sounddevice as sd
import speech_recognition as sr
from scipy.io.wavfile import write
from googletrans import Translator

FS = 44100

palabras = {
    "1": {"dog": "perro", "cat": "gato", "house": "casa", "water": "agua",
          "book": "libro", "apple": "manzana"},
    "2": {"window": "ventana", "mountain": "montaña", "kitchen": "cocina",
          "yellow": "amarillo", "teacher": "profesor", "bridge": "puente"},
    "3": {"thought": "pensamiento", "enough": "suficiente", "island": "isla",
          "comfortable": "cómodo", "schedule": "horario", "squirrel": "ardilla"},
}

print("""
 🗣️  HABLA CORRECTO 🎤
 ---------------------
 Verás una palabra en español.
 Dila en inglés al micrófono.
""")

print("Elige la dificultad:")
print("1 🟢 Fácil (3 vidas)")
print("2 🟡 Medio (2 vidas)")
print("3 🔴 Difícil (1 vida)")
nivel = input("👉 Tu elección: ")
while nivel not in palabras:
    nivel = input("❌ Elige 1, 2 o 3: ")

vidas = 4 - int(nivel)
puntos = 0
respaldo = palabras[nivel]
lista = list(respaldo.keys())
random.shuffle(lista)

traductor = Translator()
reconocedor = sr.Recognizer()

for palabra_en in lista:
    if vidas == 0:
        break

    
    try:
        resultado = traductor.translate(palabra_en, src="en", dest="es")
        if inspect.isawaitable(resultado):
            resultado = asyncio.run(resultado)
        palabra_es = resultado.text
    except Exception:
        palabra_es = respaldo[palabra_en]

    print("\n❤️ Vidas:", vidas, " ⭐ Puntos:", puntos)
    print("🇪🇸 Palabra:", palabra_es.upper())
    input("Pulsa ENTER y di la palabra en inglés... ")


    print("🔴 Grabando...")
    audio = sd.rec(3 * FS, samplerate=FS, channels=1, dtype="int16")
    sd.wait()
    write("voz.wav", FS, audio)

    
    try:
        with sr.AudioFile("voz.wav") as fuente:
            datos = reconocedor.record(fuente)
        dicho = reconocedor.recognize_google(datos, language="en-US").lower()
    except sr.UnknownValueError:
        dicho = ""
    except sr.RequestError:
        print("⚠️ No hay conexión con el servicio de voz.")
        dicho = ""

    print("👂 Escuché:", dicho)


    if palabra_en in dicho:
        print("🎉 ¡Correcto! +10 puntos")
        puntos = puntos + 10
    else:
        print("❌ Incorrecto. Era:", palabra_en)
        vidas = vidas - 1


if vidas == 0:
    print("\n💀 GAME OVER 💀")
else:
    print("\n🏁 ¡Terminaste todas las palabras! 🏁")
print("⭐ Puntos finales:", puntos)
