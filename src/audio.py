"""Síntese local em processo separado para não bloquear o ciclo do Tk."""
import subprocess
import sys
from pathlib import Path


def falar(texto):
    import pyttsx3

    motor = pyttsx3.init()
    try:
        falhas = []
        motor.connect('error', lambda name, exception: falhas.append(exception))
        vozes = motor.getProperty('voices')
        for voz in vozes:
            if 'portugu' in (voz.name + str(voz.languages)).lower():
                motor.setProperty('voice', voz.id)
                break
        motor.say(texto)
        motor.runAndWait()
        if falhas:
            raise RuntimeError('Falha na síntese de áudio.')
    finally:
        motor.stop()


class ReprodutorAudio:
    def __init__(self, iniciar_processo=subprocess.Popen):
        self.iniciar_processo = iniciar_processo
        self.processo = None

    def reproduzir(self, texto):
        self.parar()
        self.processo = self.iniciar_processo(
            [sys.executable, '-m', 'src.audio', texto],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
            cwd=str(Path(__file__).resolve().parent.parent),
        )

    def verificar_erro(self):
        if self.processo is None or self.processo.poll() is None:
            return None
        processo, self.processo = self.processo, None
        processo.communicate()
        if processo.returncode:
            return 'Falha de áudio. A mensagem continua disponível na tela.'
        return None

    def parar(self):
        if self.processo is not None:
            processo, self.processo = self.processo, None
            if processo.poll() is None:
                processo.terminate()
            try:
                processo.communicate(timeout=1)
            except subprocess.TimeoutExpired:
                processo.kill()
                processo.communicate()


if __name__ == '__main__':
    try:
        falar(sys.argv[1])
    except Exception:
        sys.stderr.write('Falha na síntese local de áudio.\n')
        sys.exit(1)
