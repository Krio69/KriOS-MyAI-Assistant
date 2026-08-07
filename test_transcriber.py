from voice.transcriber import transcriber

text = transcriber.transcribe("recordings/input.wav")

print("\nYou said:")
print(text)